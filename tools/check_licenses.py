"""License-record check. Works offline from the two lockfiles and docs/licenses/.

Fails, listing each package, when a locked package has no record, only a record of
another version, or a decision that is not an adoption. A restricted package, or one
adopted for the GPU add-on only, must be reachable only through a `gpu` extra.
"""

import argparse
import re
import sys
import tomllib
from pathlib import Path

from contract.artifacts import ArtifactError, read_artifact

ROOT = Path(__file__).resolve().parents[1]
ENVIRONMENTS = ("envs/serve", "envs/train")
ADOPTIONS = frozenset({"adopted", "adopted-gpu-addon"})
GPU_EXTRA = "gpu"


def canonical_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def load_records(root: Path) -> tuple[dict[tuple[str, str], dict], list[str]]:
    """Python package records by (name, version), and any problems found in the files."""
    records: dict[tuple[str, str], dict] = {}
    problems = []
    seen = set()
    folder = root / "docs" / "licenses"
    files = sorted(p for p in folder.glob("*") if p.suffix in {".yaml", ".yml", ".json"})
    if not files:
        problems.append("docs/licenses/: no license records found")
    for path in files:
        relative = path.relative_to(root).as_posix()
        try:
            document = read_artifact(path, "license-records")
        except ArtifactError as error:
            problems.append(f"{relative}: {error}")
            continue
        for record in document["records"]:
            name = record["name"]
            if record["kind"] == "python-package":
                name = canonical_name(name)
            key = (record["kind"], name, record["version"])
            if key in seen:
                problems.append(f"{relative}: {name} {record['version']} is recorded twice")
            seen.add(key)
            if record["kind"] == "python-package":
                records[(name, record["version"])] = record
    return records, problems


def _first_party(package: dict, project: Path, root: Path) -> bool:
    """True for the repo's own projects: the root contract package and the environments."""
    own = {root.resolve(), *((root / env).resolve() for env in ENVIRONMENTS)}
    source = package.get("source", {})
    return any(
        kind in source and (project / source[kind]).resolve() in own
        for kind in ("virtual", "editable", "directory")
    )


def _matches(packages: list[dict], dependency: dict) -> list[int]:
    return [
        index
        for index, package in enumerate(packages)
        if package["name"] == dependency["name"]
        and ("version" not in dependency or package.get("version") == dependency["version"])
        and ("source" not in dependency or package.get("source") == dependency["source"])
    ]


def _reachable(packages: list[dict], start: list[dict]) -> set[int]:
    """Indexes of every package pulled in by the `start` dependencies, on any platform."""
    found: set[int] = set()
    visited = set()
    queue = list(start)
    while queue:
        dependency = queue.pop()
        for index in _matches(packages, dependency):
            found.add(index)
            for extra in (None, *dependency.get("extra", [])):
                if (index, extra) in visited:
                    continue
                visited.add((index, extra))
                package = packages[index]
                if extra is None:
                    queue.extend(package.get("dependencies", []))
                else:
                    queue.extend(package.get("optional-dependencies", {}).get(extra, []))
    return found


def check_lockfile(root: Path, environment: str, records: dict) -> list[str]:
    lockfile = root / environment / "uv.lock"
    label = f"{environment}/uv.lock"
    try:
        packages = tomllib.loads(lockfile.read_text(encoding="utf-8"))["package"]
        project = (root / environment).resolve()
        own = [_first_party(package, project, root) for package in packages]
        tops = [
            package
            for package, mine in zip(packages, own)
            if mine and "virtual" in package["source"]
        ]
        if len(tops) != 1:
            raise ValueError("the environment's own project entry is missing")
        top = tops[0]
        default = list(top.get("dependencies", []))
        for group in top.get("dev-dependencies", {}).values():
            default.extend(group)
        by_default = _reachable(packages, default)
        by_extra = {
            extra: _reachable(packages, dependencies)
            for extra, dependencies in top.get("optional-dependencies", {}).items()
        }
        problems = []
        for index, package in enumerate(packages):
            if own[index]:
                continue
            name, version = canonical_name(package["name"]), package.get("version", "(no version)")
            where = f"{label}: {name} {version}"
            record = records.get((name, version))
            if record is None:
                others = sorted(v for n, v in records if n == name)
                if others:
                    problems.append(f"{where}: wrong version, records cover {', '.join(others)}")
                else:
                    problems.append(f"{where}: no license record")
                continue
            if record["decision"] not in ADOPTIONS:
                problems.append(
                    f"{where}: not adopted (decision {record['decision']}, license {record['license']})"
                )
                continue
            if record["decision"] == "adopted-gpu-addon" or record["compatibility"] == "restricted":
                if index in by_default:
                    problems.append(f"{where}: GPU add-on only, but part of the default install")
                wrong = sorted(e for e, found in by_extra.items() if e != GPU_EXTRA and index in found)
                if wrong:
                    problems.append(f"{where}: GPU add-on only, but pulled in by extra {', '.join(wrong)}")
        return problems
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return [f"{label}: unreadable lockfile: {type(error).__name__}: {error}"]


def check(root: Path) -> list[str]:
    records, problems = load_records(root)
    for environment in ENVIRONMENTS:
        problems.extend(check_lockfile(root, environment, records))
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    problems = check(parser.parse_args(argv).root.resolve())
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        print(f"license check: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print("license check: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
