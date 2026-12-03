"""One canonical form and one SHA-256 core for every hash in the factory.

The canonical form of a value is compact JSON with sorted keys, encoded as UTF-8,
with every line ending inside every string turned into LF. The same data therefore
hashes the same however it was ordered, saved or loaded (JSON or YAML).
"""

import hashlib
import json
import math
from collections.abc import Mapping

# Settings hashes are tagged so one can never be mistaken for a content hash.
_CONTENT_TAG = b""
_SETTINGS_TAG = b"dark-factory:settings\n"


class CanonicalError(ValueError):
    """A value has no canonical form. `field` is the path to the offending part."""

    def __init__(self, field: str, problem: str):
        super().__init__(f"{field}: {problem}")
        self.field = field
        self.problem = problem


def child_field(parent: str, key: str | int) -> str:
    """Name a field below `parent`, for error messages. The document root is `$`."""
    if isinstance(key, int):
        return f"{parent}[{key}]"
    return key if parent == "$" else f"{parent}.{key}"


def normalise(value: object) -> object:
    """Return a copy of `value` built only from plain JSON types, with LF line endings."""
    return _normalise(value, "$", set())


def _normalise(value: object, field: str, open_containers: set[int]) -> object:
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, str):
        return _text(value, field)
    if isinstance(value, int):
        return int.__int__(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise CanonicalError(field, f"{float.__repr__(value)} is not a finite number")
        return float.__float__(value)
    if not isinstance(value, (Mapping, list, tuple)):
        raise CanonicalError(field, f"type {type(value).__name__} is not allowed")

    if id(value) in open_containers:
        raise CanonicalError(field, "the value contains itself")
    open_containers.add(id(value))
    try:
        if isinstance(value, Mapping):
            result = {}
            for key, item in value.items():
                if not isinstance(key, str):
                    raise CanonicalError(field, f"key {key!r} is not a string")
                name = _text(key, field)
                if name in result:
                    raise CanonicalError(
                        child_field(field, name), "two keys differ only in line endings"
                    )
                result[name] = _normalise(item, child_field(field, name), open_containers)
            return result
        return [
            _normalise(item, child_field(field, index), open_containers)
            for index, item in enumerate(value)
        ]
    finally:
        open_containers.discard(id(value))


def _text(value: str, field: str) -> str:
    text = str.__str__(value).replace("\r\n", "\n").replace("\r", "\n")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        raise CanonicalError(field, "the text cannot be encoded as UTF-8") from None
    return text


def canonical_bytes(value: object) -> bytes:
    """The exact bytes that get hashed."""
    return json.dumps(
        normalise(value),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def _sha256(tag: bytes, value: object) -> str:
    return hashlib.sha256(tag + canonical_bytes(value)).hexdigest()


def content_hash(value: object) -> str:
    """SHA-256 hex of content: an artifact, or any JSON-like value."""
    return _sha256(_CONTENT_TAG, value)


def settings_hash(settings: Mapping) -> str:
    """SHA-256 hex of a settings object. Never equal to a content hash of the same data."""
    if not isinstance(settings, Mapping):
        raise CanonicalError("$", "settings must be a mapping")
    return _sha256(_SETTINGS_TAG, settings)
