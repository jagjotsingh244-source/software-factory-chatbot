import pytest

from contract.artifacts import SchemaViolationError, write_artifact
from tools import check_licenses


def lock(environment, default=("alpha",), gpu=("beta",), other=(), dev=()):
    """A minimal lockfile: alpha by default, beta (which needs gamma) in the gpu extra."""

    def names(items):
        return ", ".join(f'{{ name = "{item}" }}' for item in items)

    packages = "".join(
        f'[[package]]\nname = "{name}"\nversion = "1.0"\n'
        f'source = {{ registry = "https://pypi.org/simple" }}\n{extra}\n'
        for name, extra in (
            ("alpha", ""),
            ("beta", 'dependencies = [{ name = "gamma", extra = ["cuda"] }]\n'),
            ("gamma", '[package.optional-dependencies]\ncuda = [{ name = "delta" }]\n'),
            ("delta", ""),
        )
    )
    return (
        "version = 1\n"
        + packages
        + '[[package]]\nname = "dark-factory-contract"\nversion = "0.1.0"\n'
        'source = { editable = "../../" }\n'
        f'[[package]]\nname = "{environment}-env"\nversion = "0.0.0"\n'
        'source = { virtual = "." }\n'
        f'dependencies = [{names(default)}, {{ name = "dark-factory-contract" }}]\n'
        f"[package.optional-dependencies]\ngpu = [{names(gpu)}]\nother = [{names(other)}]\n"
        f"[package.dev-dependencies]\ndev = [{names(dev)}]\n"
    )


def record(name, version="1.0", compatibility="compatible", decision="adopted"):
    return {
        "kind": "python-package",
        "name": name,
        "version": version,
        "license": "MIT",
        "terms": "https://example.org/terms",
        "compatibility": compatibility,
        "decision": decision,
    }


def records(**changes):
    found = {name: record(name) for name in ("alpha", "beta", "gamma", "delta")}
    found.update(changes)
    return [entry for entry in found.values() if entry]


def build(root, entries, **lock_options):
    for environment in ("serve", "train"):
        folder = root / "envs" / environment
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "uv.lock").write_text(lock(environment, **lock_options), encoding="utf-8")
    write_artifact(
        root / "docs/licenses/p.yaml", {"schema_version": 1, "records": entries}, "license-records"
    )
    return root


def test_complete_records_pass(tmp_path):
    assert check_licenses.check(build(tmp_path, records())) == []


def test_every_gap_is_listed(tmp_path):
    entries = records(
        alpha=None,
        beta=record("beta", version="0.9"),
        gamma=record("gamma", compatibility="unknown", decision="pending"),
        delta=record("delta", compatibility="incompatible", decision="rejected"),
    )
    problems = check_licenses.check(build(tmp_path, entries))
    for environment in ("serve", "train"):
        found = [p for p in problems if p.startswith(f"envs/{environment}/uv.lock")]
        assert len(found) == 4
        text = "\n".join(found)
        assert "alpha 1.0: no license record" in text
        assert "beta 1.0: wrong version, records cover 0.9" in text
        assert "gamma 1.0: not adopted (decision pending" in text
        assert "delta 1.0: not adopted (decision rejected" in text
    assert check_licenses.main(["--root", str(tmp_path)]) == 1


def test_names_match_however_they_are_spelled(tmp_path):
    entries = records(alpha=record("Alpha"))
    assert check_licenses.check(build(tmp_path, entries)) == []


GPU_ONLY = [
    record("delta", compatibility="restricted", decision="adopted-gpu-addon"),
    record("delta", compatibility="compatible", decision="adopted-gpu-addon"),
]


@pytest.mark.parametrize("entry", GPU_ONLY)
def test_a_gpu_only_package_may_sit_behind_the_gpu_extra(tmp_path, entry):
    assert check_licenses.check(build(tmp_path, records(delta=entry))) == []


@pytest.mark.parametrize(
    ("options", "message"),
    [
        ({"default": ("alpha", "beta")}, "part of the default install"),
        ({"other": ("beta",)}, "pulled in by extra other"),
        ({"dev": ("beta",)}, "part of the default install"),
    ],
)
@pytest.mark.parametrize("entry", GPU_ONLY)
def test_a_gpu_only_package_outside_the_gpu_extra_fails(tmp_path, entry, options, message):
    problems = check_licenses.check(build(tmp_path, records(delta=entry), **options))
    assert len(problems) == 2
    assert all("delta 1.0" in p and message in p for p in problems)


@pytest.mark.parametrize("content", [None, "not = [toml", "version = 1\n", "package = 3\n"])
def test_an_unreadable_lockfile_fails(tmp_path, content):
    build(tmp_path, records())
    lockfile = tmp_path / "envs/train/uv.lock"
    lockfile.unlink() if content is None else lockfile.write_text(content, encoding="utf-8")
    problems = check_licenses.check(tmp_path)
    assert len(problems) == 1
    assert problems[0].startswith("envs/train/uv.lock: unreadable lockfile")


def test_a_third_party_path_dependency_still_needs_a_record(tmp_path):
    build(tmp_path, records())
    lockfile = tmp_path / "envs/serve/uv.lock"
    lockfile.write_text(
        lockfile.read_text() + '[[package]]\nname = "vendored"\nversion = "2"\n'
        'source = { directory = "../../vendored" }\n'
    )
    assert check_licenses.check(tmp_path) == ["envs/serve/uv.lock: vendored 2: no license record"]


def test_missing_or_broken_records_fail(tmp_path):
    build(tmp_path, records())
    (tmp_path / "docs/licenses/p.yaml").write_text("schema_version: 1\nrecords: []\n")
    assert any(p.startswith("docs/licenses/p.yaml") for p in check_licenses.check(tmp_path))
    (tmp_path / "docs/licenses/p.yaml").unlink()
    assert "docs/licenses/: no license records found" in check_licenses.check(tmp_path)


def test_a_package_recorded_twice_fails(tmp_path):
    problems = check_licenses.check(build(tmp_path, [*records(), record("alpha")]))
    assert problems == ["docs/licenses/p.yaml: alpha 1.0 is recorded twice"]


@pytest.mark.parametrize(
    ("compatibility", "decision"),
    [
        ("unknown", "adopted"),
        ("incompatible", "adopted"),
        ("restricted", "adopted"),
        ("unknown", "adopted-gpu-addon"),
    ],
)
def test_a_record_cannot_adopt_what_is_not_compatible(tmp_path, compatibility, decision):
    entry = record("alpha", compatibility=compatibility, decision=decision)
    with pytest.raises(SchemaViolationError):
        build(tmp_path, [entry])


def test_every_package_locked_in_this_repository_has_a_record():
    assert check_licenses.check(check_licenses.ROOT) == []


def test_the_base_model_and_serving_engine_are_recorded():
    found = {
        (entry["kind"], entry["name"])
        for entry in check_licenses.read_artifact(
            check_licenses.ROOT / "docs/licenses/other.yaml", "license-records"
        )["records"]
    }
    assert {("model", "Qwen/Qwen3.5-4B"), ("tool", "llama.cpp")} <= found
