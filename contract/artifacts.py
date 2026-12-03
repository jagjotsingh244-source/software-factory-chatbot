"""Validated reading and writing of JSON and YAML artifacts.

Every artifact is a mapping with a top-level integer `schema_version` and is checked
against `contract/schemas/<name>.v<version>.schema.json`. A write either replaces
the whole file or changes nothing.
"""

import json
import os
import re
import stat
import tempfile
from collections.abc import Hashable, Mapping
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

from contract.hashing import CanonicalError, canonical_bytes, child_field, content_hash, normalise

SCHEMA_DIR = Path(__file__).resolve().parent / "schemas"
_SCHEMA_NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
# YAML 1.1 reads `1e-3` as text, though it is a number in JSON and to people.
_EXPONENT_NUMBER = re.compile(r"^[-+]?[0-9][0-9_]*(?:\.[0-9_]*)?[eE][-+]?[0-9]+$")
_JSON_SUFFIXES = {".json"}
_YAML_SUFFIXES = {".yaml", ".yml"}


class ArtifactError(ValueError):
    """An artifact was refused. `field` names what is wrong; `$` is the whole document."""

    def __init__(self, field: str, problem: str):
        super().__init__(f"{field}: {problem}")
        self.field = field
        self.problem = problem


class MissingSchemaVersionError(ArtifactError):
    pass


class UnknownSchemaError(ArtifactError):
    pass


class SchemaViolationError(ArtifactError):
    pass


class InvalidValueError(ArtifactError):
    """A value that cannot be stored, such as NaN or a non-string key."""


class UnreadableArtifactError(ArtifactError):
    pass


class UnsupportedFormatError(ArtifactError):
    pass


def schema_path(name: str, version: int) -> Path:
    return SCHEMA_DIR / f"{name}.v{version}.schema.json"


def load_schema(name: str, version: int) -> dict:
    if not _SCHEMA_NAME.fullmatch(name):
        raise UnknownSchemaError("schema", f"unknown schema {name!r}")
    path = schema_path(name, version)
    if not path.is_file():
        if any(SCHEMA_DIR.glob(f"{name}.v*.schema.json")):
            raise UnknownSchemaError("schema_version", f"schema {name!r} has no version {version}")
        raise UnknownSchemaError("schema", f"unknown schema {name!r}")
    return json.loads(path.read_text(encoding="utf-8"))


def validate(data: object, schema: str) -> dict:
    """Check `data` against the named schema and return its normalised copy."""
    if not isinstance(data, Mapping):
        raise SchemaViolationError("$", "an artifact must be a mapping")
    if "schema_version" not in data:
        raise MissingSchemaVersionError("schema_version", "missing")
    version = data["schema_version"]
    if not isinstance(version, int) or isinstance(version, bool):
        raise SchemaViolationError("schema_version", "must be a whole number")
    definition = load_schema(schema, version)
    try:
        clean = normalise(data)
    except CanonicalError as error:
        raise InvalidValueError(error.field, error.problem) from None
    error = best_match(Draft202012Validator(definition).iter_errors(clean))
    if error is not None:
        raise SchemaViolationError(_field_of(error), error.message)
    return clean


def _field_of(error) -> str:
    field = "$"
    for part in error.absolute_path:
        field = child_field(field, part)
    if list(error.absolute_schema_path)[-2:-1] == ["propertyNames"]:
        return child_field(field, error.instance)
    if error.validator == "required":
        for name in error.validator_value:
            if name not in error.instance:
                return child_field(field, name)
    if error.validator == "additionalProperties":
        known = error.schema.get("properties", {})
        patterns = error.schema.get("patternProperties", {})
        for name in error.instance:
            if name not in known and not any(re.search(p, name) for p in patterns):
                return child_field(field, name)
    return field


class _StrictLoader(yaml.SafeLoader):
    """Safe YAML that keeps dates as text, as JSON does, and refuses repeated keys."""

    yaml_implicit_resolvers = {
        first: [(tag, pattern) for tag, pattern in found if tag != "tag:yaml.org,2002:timestamp"]
        for first, found in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            if key_node.tag == "tag:yaml.org,2002:merge":
                continue
            key = self.construct_object(key_node, deep=True)
            if isinstance(key, Hashable):
                if key in seen:
                    raise yaml.constructor.ConstructorError(
                        None, None, f"repeated key {key!r}", key_node.start_mark
                    )
                seen.add(key)
        return super().construct_mapping(node, deep=deep)


class _Dumper(yaml.SafeDumper):
    """Safe YAML output that quotes any text the loader would take for a number."""


for _yaml_class in (_StrictLoader, _Dumper):
    _yaml_class.add_implicit_resolver(
        "tag:yaml.org,2002:float", _EXPONENT_NUMBER, list("-+0123456789")
    )


def _unique_object(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"repeated key {key!r}")
        result[key] = value
    return result


def _no_constant(name: str):
    raise ValueError(f"{name} is not a finite number")


def _format_of(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in _JSON_SUFFIXES:
        return "json"
    if suffix in _YAML_SUFFIXES:
        return "yaml"
    raise UnsupportedFormatError("$", f"{path.name}: artifacts are .json, .yaml or .yml files")


def _parse(text: str, kind: str) -> object:
    if kind == "json":
        return json.loads(text, object_pairs_hook=_unique_object, parse_constant=_no_constant)
    return yaml.load(text, Loader=_StrictLoader)


def _render(data: dict, kind: str) -> str:
    if kind == "json":
        return json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    return yaml.dump(
        data, Dumper=_Dumper, sort_keys=True, allow_unicode=True, default_flow_style=False
    )


def load_document(path: str | os.PathLike) -> object:
    """Parse a JSON or YAML file strictly, without validating it."""
    path = Path(path)
    kind = _format_of(path)
    try:
        return _parse(path.read_text(encoding="utf-8-sig"), kind)
    except (
        OSError,
        ValueError,
        yaml.YAMLError,
        RecursionError,
        # PyYAML lets these out for an explicit tag on a bad scalar, such as `!!int ''`.
        IndexError,
        KeyError,
        AttributeError,
    ) as error:
        raise UnreadableArtifactError("$", f"cannot read {path}: {error}") from None


def read_artifact(path: str | os.PathLike, schema: str) -> dict:
    return validate(load_document(path), schema)


def write_artifact(path: str | os.PathLike, data: Mapping, schema: str) -> str:
    """Validate `data`, write it atomically and return its content hash.

    Nothing on disk changes if the data is refused.
    """
    path = Path(path)
    kind = _format_of(path)
    clean = validate(data, schema)
    text = _render(clean, kind)
    if canonical_bytes(_parse(text, kind)) != canonical_bytes(clean):
        raise InvalidValueError("$", f"the data would not read back unchanged from {kind}")
    _replace_file(path, text.encode("utf-8"))
    return content_hash(clean)


def _replace_file(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o644
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
    _sync_folder(path.parent)


def _sync_folder(folder: Path) -> None:
    if os.name != "posix":  # Windows cannot open a folder to flush it
        return
    handle = os.open(folder, os.O_RDONLY)
    try:
        os.fsync(handle)
    finally:
        os.close(handle)
