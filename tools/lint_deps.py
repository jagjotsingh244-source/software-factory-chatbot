"""Dependency-direction lint. Exits non-zero, naming file and line, on a forbidden import.

Rules (initiative spine, AD-9 and AD-18):
  contract/     imports no other unit, and only the libraries in contract/dependencies.yaml
  runtime/      imports no repo code except contract/
  kit/          never imports lab/
  serve side    (kit, runtime, lab outside lab/training) never imports lab.training
  lab/training  (train env) imports no repo code except contract/ and itself

Both `import` statements and `importlib` / `__import__` calls with a literal name count.
"""

import argparse
import ast
import sys
from pathlib import Path

from contract.artifacts import ArtifactError, read_artifact

ROOT = Path(__file__).resolve().parents[1]
UNIT_FOLDERS = ("contract", "kit", "runtime", "lab")
REPO_PACKAGES = frozenset(
    {"contract", "kit", "runtime", "lab", "agents", "tools", "tests", "envs", "docs", "spikes"}
)
SKIPPED_FOLDERS = frozenset({".venv", "__pycache__", "node_modules"})


def allowed_contract_imports(root: Path) -> frozenset[str]:
    listed = read_artifact(root / "contract" / "dependencies.yaml", "dependencies")["allowed"]
    return frozenset(name for entry in listed for name in entry["imports"])


def _within(name: str, package: str) -> bool:
    return name == package or name.startswith(package + ".")


def forbidden(relative: Path, name: str, allowed: frozenset[str]) -> str | None:
    """Why the file at `relative` may not import the dotted `name`, or None if it may."""
    unit = relative.parts[0]
    top = name.split(".")[0]
    if unit == "contract":
        if top == "contract" or top in sys.stdlib_module_names or top in allowed:
            return None
        if top in REPO_PACKAGES:
            return f"contract/ imports no other unit, but imports {name}"
        return f"{name} is not on the contract/ list in contract/dependencies.yaml"
    if unit == "lab" and relative.parts[1:2] == ("training",):
        if top not in REPO_PACKAGES or _within(name, "contract") or _within(name, "lab.training"):
            return None
        return f"train-env code (lab/training) may not import serve-env code: {name}"
    if unit == "runtime" and top in REPO_PACKAGES and top not in {"contract", "runtime"}:
        return f"runtime/ imports only contract/, but imports {name}"
    if unit == "kit" and top == "lab":
        return f"kit/ never imports lab/, but imports {name}"
    if _within(name, "lab.training"):
        return f"serve-env code may not import train-env code: {name}"
    return None


def _resolve_relative(package: list[str], level: int, module: str) -> str:
    base = package[: len(package) - (level - 1)] if level - 1 <= len(package) else []
    return ".".join([*base, *([module] if module else [])])


def _literal(node: ast.expr | None) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _argument(call: ast.Call, position: int, keyword: str) -> ast.expr | None:
    if len(call.args) > position:
        return call.args[position]
    return next((item.value for item in call.keywords if item.arg == keyword), None)


def imported_names(tree: ast.AST, relative: Path):
    """Yield (line, dotted name) for everything the module imports."""
    package = list(relative.parent.parts)
    module = package if relative.stem == "__init__" else [*package, relative.stem]
    importlib_names = {"importlib"}
    import_module_names: set[str] = set()
    dunder_names = {"__import__"}
    builtins_names = {"builtins", "__builtins__"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "importlib" and alias.asname:
                    importlib_names.add(alias.asname)
                if alias.name == "builtins" and alias.asname:
                    builtins_names.add(alias.asname)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            for alias in node.names:
                if node.module == "importlib" and alias.name == "import_module":
                    import_module_names.add(alias.asname or alias.name)
                if node.module == "builtins" and alias.name == "__import__":
                    dunder_names.add(alias.asname or alias.name)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            source = node.module or ""
            if node.level:
                source = _resolve_relative(package, node.level, source)
            for alias in node.names:
                if alias.name == "*":
                    yield node.lineno, source
                else:
                    yield node.lineno, f"{source}.{alias.name}" if source else alias.name
        elif isinstance(node, ast.Call):
            function = node.func
            owner = (
                function.value.id
                if isinstance(function, ast.Attribute) and isinstance(function.value, ast.Name)
                else None
            )
            plain = function.id if isinstance(function, ast.Name) else None
            is_import_module = plain in import_module_names or (
                owner in importlib_names and function.attr == "import_module"
            )
            is_dunder = plain in dunder_names or (
                owner in builtins_names | importlib_names and function.attr == "__import__"
            )
            if not (is_import_module or is_dunder):
                continue
            name = _literal(_argument(node, 0, "name"))
            if name is None:
                continue
            if is_import_module and name.startswith("."):
                anchor_node = _argument(node, 1, "package")
                anchor = _literal(anchor_node)
                if isinstance(anchor_node, ast.Name):
                    anchor = {"__package__": ".".join(package), "__name__": ".".join(module)}.get(
                        anchor_node.id
                    )
                if anchor is None:
                    continue
                level = len(name) - len(name.lstrip("."))
                name = _resolve_relative(anchor.split("."), level, name.lstrip("."))
            yield node.lineno, name
            if is_dunder:
                wanted = _argument(node, 3, "fromlist")
                if isinstance(wanted, (ast.List, ast.Tuple)):
                    for item in wanted.elts:
                        if _literal(item) not in (None, "*"):
                            yield node.lineno, f"{name}.{_literal(item)}"


def lint(root: Path, allowed: frozenset[str]) -> list[str]:
    problems = []
    for unit in UNIT_FOLDERS:
        for path in sorted((root / unit).rglob("*.py")):
            relative = path.relative_to(root)
            if SKIPPED_FOLDERS.intersection(relative.parts):
                continue
            try:
                tree = ast.parse(path.read_bytes(), filename=str(relative))
            except (OSError, SyntaxError, ValueError) as error:
                line = getattr(error, "lineno", None) or 1
                problems.append(f"{relative.as_posix()}:{line}: cannot be checked: {error}")
                continue
            found = set()
            for line, name in imported_names(tree, relative):
                reason = forbidden(relative, name, allowed)
                if reason:
                    found.add((line, reason))
            problems.extend(f"{relative.as_posix()}:{line}: {reason}" for line, reason in sorted(found))
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    root = parser.parse_args(argv).root.resolve()
    try:
        allowed = allowed_contract_imports(root)
    except ArtifactError as error:
        print(f"contract/dependencies.yaml: {error}", file=sys.stderr)
        return 1
    problems = lint(root, allowed)
    for problem in problems:
        print(problem, file=sys.stderr)
    if not problems:
        print("dependency lint: ok")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
