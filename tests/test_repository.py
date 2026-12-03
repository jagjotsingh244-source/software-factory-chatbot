"""The repository itself: schemas, pins, the contract/ list and what a default sync pulls."""

import re
import tomllib

import pytest

from contract.artifacts import read_artifact
from tools import check_licenses, validate_schemas

ROOT = validate_schemas.ROOT


def toml(relative):
    return tomllib.loads((ROOT / relative).read_text(encoding="utf-8"))


def locked(environment):
    found = {}
    for package in toml(f"envs/{environment}/uv.lock")["package"]:
        found.setdefault(package["name"], set()).add(package.get("version"))
    return found


def test_all_schemas_and_artifacts_pass():
    assert validate_schemas.check(ROOT) == []


def copy_artifacts(root):
    """A small repository holding the artifacts the schema check expects."""
    for source in ("contract/constants.yaml", "contract/dependencies.yaml", "docs/licenses/other.yaml"):
        copy = root / source
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes((ROOT / source).read_bytes())


@pytest.mark.parametrize(
    ("relative", "text", "message"),
    [
        ("contract/constants.yaml", "schema_version: 1\n", "contract/constants.yaml: constants"),
        ("kit/ladders/build.yaml", "schema_version: 1\n", "kit/ladders/build.yaml: no schema assigned"),
        ("lab/evidence/one.json", "{}", "lab/evidence/one.json: no schema assigned"),
    ],
)
def test_schema_check_fails_on_bad_or_unassigned_artifacts(tmp_path, relative, text, message):
    copy_artifacts(tmp_path)
    assert validate_schemas.check(tmp_path) == []
    target = tmp_path / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    problems = validate_schemas.check(tmp_path)
    assert len(problems) == 1 and problems[0].startswith(message), problems
    assert validate_schemas.main(["--root", str(tmp_path)]) == 1


def test_schema_check_fails_on_a_missing_required_artifact(tmp_path):
    copy_artifacts(tmp_path)
    (tmp_path / "contract/constants.yaml").unlink()
    assert validate_schemas.check(tmp_path) == ["contract/constants.yaml: expected artifact is missing"]


SOUND = '{"type": "object", "properties": {"schema_version": {"const": 1}}}'


@pytest.mark.parametrize(
    ("name", "text", "message"),
    [
        ("misnamed.json", SOUND, "misnamed.json: schema files are named"),
        ("x.v1.schema.json", SOUND.replace('"object"', '"nonsense"'), "x.v1.schema.json: not a sound"),
        ("x.v2.schema.json", SOUND, "x.v2.schema.json: declares schema_version 1, name says 2"),
    ],
)
def test_schema_check_fails_on_a_bad_schema_file(tmp_path, monkeypatch, name, text, message):
    (tmp_path / name).write_text(text, encoding="utf-8")
    problems = validate_schemas.check_schemas(tmp_path)
    assert len(problems) == 1 and problems[0].startswith(message), problems
    monkeypatch.setattr(validate_schemas, "SCHEMA_DIR", tmp_path)
    assert validate_schemas.check(ROOT) == problems


def test_contract_dependencies_are_exactly_the_recorded_list():
    listed = read_artifact(ROOT / "contract/dependencies.yaml", "dependencies")["allowed"]
    due = {e["distribution"].lower() for e in listed}
    declared = {re.split("==| @ ", line)[0].lower() for line in toml("pyproject.toml")["project"]["dependencies"]}
    # The spaCy model is data for spaCy, installed from its pinned release wheel (Story 1.2).
    assert declared - {"en-core-web-sm"} == due


def test_contract_resolves_identically_in_both_environments():
    def closure(environment):
        packages = toml(f"envs/{environment}/uv.lock")["package"]
        found = check_licenses._reachable(packages, [{"name": "dark-factory-contract"}])
        return {(packages[i]["name"], packages[i]["version"]) for i in found}

    assert closure("serve") == closure("train")


PINS = {
    "serve": {
        "fastapi": "0.136.3",
        "modal": "1.6.4",
        "sentence-transformers": "6.3.0",
        "sqlite-vec": "0.1.9",
        "transformers": "5.22.2",
        "typer": "0.29.3",
        "vllm": "0.34.0",
    },
    "train": {
        "causal-conv1d": "1.7.0",
        "flash-linear-attention": "0.6.0",
        "peft": "0.22.0",
        "transformers": "5.24.1",
        "trl": "1.19.0",
    },
}


@pytest.mark.parametrize("environment", PINS)
def test_the_lockfile_holds_the_stack_pins(environment):
    found = locked(environment)
    for name, version in PINS[environment].items():
        assert found[name] == {version}, name
    project = toml(f"envs/{environment}/pyproject.toml")
    assert project["project"]["requires-python"] == "==3.12.*"
    assert project["tool"]["uv"]["required-version"] == "==0.12.17"


HEAVY = {"torch", "vllm", "transformers", "sentence-transformers", "trl", "peft", "triton",
         "flash-linear-attention", "causal-conv1d"}


@pytest.mark.parametrize("environment", PINS)
def test_a_default_sync_pulls_no_gpu_libraries(environment):
    packages = toml(f"envs/{environment}/uv.lock")["package"]
    top = next(p for p in packages if p["source"] == {"virtual": "."})
    default = [*top["dependencies"], *top["dev-dependencies"]["dev"]]
    names = {packages[i]["name"] for i in check_licenses._reachable(packages, default)}
    assert not names & HEAVY
    assert not [n for n in names if n.startswith(("nvidia", "cuda"))]


def test_environments_do_not_share_the_other_side():
    assert not {"trl", "peft"} & set(locked("serve"))
    assert not {"vllm", "modal", "fastapi"} & set(locked("train"))
