"""Schema check: every schema is sound and every governed or assigned artifact passes.

Only JSON and YAML files in the governed folders and matching the assigned patterns below
are checked. A data file in a governed folder with no schema assigned is a failure, so a
new artifact cannot slip in there unchecked.
"""

import argparse
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from contract.artifacts import SCHEMA_DIR, ArtifactError, load_document, read_artifact

ROOT = Path(__file__).resolve().parents[1]
# Path pattern -> schema name.
ARTIFACTS = (
    ("contract/constants.yaml", "constants"),
    ("contract/dependencies.yaml", "dependencies"),
    ("docs/licenses/*.yaml", "license-records"),
)
GOVERNED_FOLDERS = ("contract", "docs", "kit/ladders", "lab/evidence")
DATA_SUFFIXES = {".json", ".yaml", ".yml"}
_SCHEMA_FILE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\.v([1-9][0-9]*)\.schema\.json")


def check_schemas(folder: Path) -> list[str]:
    problems = []
    for path in sorted(p for p in folder.iterdir() if p.suffix in DATA_SUFFIXES):
        match = _SCHEMA_FILE.fullmatch(path.name)
        if not match:
            problems.append(f"{path.name}: schema files are named <name>.v<version>.schema.json")
            continue
        try:
            schema = load_document(path)
            Draft202012Validator.check_schema(schema)
            declared = schema["properties"]["schema_version"]["const"]
        except (ArtifactError, SchemaError, KeyError, TypeError) as error:
            problems.append(f"{path.name}: not a sound artifact schema: {error}")
            continue
        if declared != int(match[1]):
            problems.append(f"{path.name}: declares schema_version {declared}, name says {match[1]}")
    return problems


def check(root: Path) -> list[str]:
    problems = check_schemas(SCHEMA_DIR)
    assigned: dict[Path, str] = {}
    for pattern, schema in ARTIFACTS:
        paths = sorted(root.glob(pattern))
        if not paths:
            problems.append(f"{pattern}: expected artifact is missing")
        assigned.update({path: schema for path in paths})
    schema_folder = root / "contract" / "schemas"
    for folder in GOVERNED_FOLDERS:
        for path in sorted((root / folder).rglob("*")):
            if path.suffix.lower() not in DATA_SUFFIXES or path.parent == schema_folder:
                continue
            if path not in assigned:
                problems.append(f"{path.relative_to(root).as_posix()}: no schema assigned")
    for path, schema in assigned.items():
        try:
            read_artifact(path, schema)
        except ArtifactError as error:
            problems.append(f"{path.relative_to(root).as_posix()}: {error}")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    problems = check(parser.parse_args(argv).root.resolve())
    for problem in problems:
        print(problem, file=sys.stderr)
    if not problems:
        print("schema check: ok")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
