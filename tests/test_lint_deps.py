import pytest

from tools import lint_deps

ALLOWED = lint_deps.allowed_contract_imports(lint_deps.ROOT)


def plant(root, relative, source):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source, encoding="utf-8")


FORBIDDEN = [
    # contract -> another unit or an unlisted library
    ("contract/a.py", "import kit"),
    ("contract/a.py", "from runtime.core import answer"),
    ("contract/a.py", "from lab import evaluation"),
    ("contract/a.py", "import tools.lint_deps"),
    ("contract/a.py", "import torch"),
    ("contract/a.py", "from requests import get"),
    ("contract/a.py", "from .. import kit"),
    ("contract/a.py", "import importlib\nimportlib.import_module('vllm')"),
    # runtime -> kit or lab
    ("runtime/a.py", "import kit.runner"),
    ("runtime/core/a.py", "from lab.evaluation import score"),
    ("runtime/core/a.py", "from ...kit import runner"),
    ("runtime/a.py", "from importlib import import_module\nimport_module('kit.cli')"),
    # kit -> lab
    ("kit/a.py", "import lab"),
    ("kit/vault/a.py", "from lab.evaluation import score"),
    ("kit/a.py", "def f():\n    from lab import evidence"),
    ("kit/a.py", "import importlib as il\nil.import_module('lab.evaluation')"),
    ("kit/a.py", "from importlib import import_module as load\nload(name='lab')"),
    ("kit/a.py", "__import__('lab.evaluation')"),
    ("kit/a.py", "__import__('lab', fromlist=['evaluation'])"),
    ("kit/a.py", "import builtins\nbuiltins.__import__('lab')"),
    ("kit/a.py", "import importlib\nimportlib.import_module('.evaluation', package='lab')"),
    ("kit/a.py", "import importlib\nimportlib.import_module('.evaluation', 'lab')"),
    # serve-env code -> train-env code
    ("lab/evaluation/a.py", "from lab.training import sft"),
    ("lab/evaluation/a.py", "from lab import training"),
    ("lab/evaluation/a.py", "from ..training import sft"),
    ("lab/a.py", "from . import training"),
    ("lab/evaluation/a.py", "import importlib\nimportlib.import_module('..training', __package__)"),
    # train-env code -> serve-env code
    ("lab/training/a.py", "import kit"),
    ("lab/training/a.py", "from runtime import core"),
    ("lab/training/a.py", "from lab.evaluation import score"),
    ("lab/training/a.py", "from .. import evaluation"),
    ("lab/training/__init__.py", "from ..evaluation import score"),
    ("lab/training/a.py", "import importlib\nimportlib.import_module('kit')"),
]


@pytest.mark.parametrize(("relative", "source"), FORBIDDEN)
def test_forbidden_imports_are_named_by_file_and_line(tmp_path, relative, source):
    plant(tmp_path, relative, "# padding\n" + source + "\n")
    problems = lint_deps.lint(tmp_path, ALLOWED)
    assert problems, source
    line = 1 + len(source.split("\n"))
    assert all(problem.startswith(f"{relative}:{line}: ") for problem in problems), problems


PERMITTED = [
    ("contract/a.py", "import json\nimport jsonschema\nimport yaml\nimport jinja2\nimport tokenizers"),
    ("contract/a.py", "import presidio_analyzer\nimport spacy\nfrom contract.hashing import content_hash"),
    ("contract/schemas/a.py", "from .. import hashing"),
    ("runtime/core/a.py", "import fastapi\nfrom contract import hashing\nfrom ..ports import model"),
    ("kit/a.py", "import modal\nfrom runtime import server\nfrom contract import hashing\nimport labels"),
    ("lab/evaluation/a.py", "from kit import runner\nfrom runtime import core\nfrom lab import evidence"),
    ("lab/training/a.py", "import torch\nfrom contract import hashing\nfrom . import data"),
    ("lab/training/a.py", "from lab.training.data import split\nfrom lab import training"),
    ("kit/a.py", "import importlib\nname = 'x'\nimportlib.import_module(name)"),
    # `site` is the standard-library module; the site/ folder holds no Python
    ("runtime/a.py", "import site"),
    ("lab/training/a.py", "import site"),
]


@pytest.mark.parametrize(("relative", "source"), PERMITTED)
def test_permitted_imports_pass(tmp_path, relative, source):
    plant(tmp_path, relative, source + "\n")
    assert lint_deps.lint(tmp_path, ALLOWED) == []


def test_a_file_that_cannot_be_parsed_fails(tmp_path):
    plant(tmp_path, "kit/a.py", "import (\n")
    assert lint_deps.lint(tmp_path, ALLOWED)[0].startswith("kit/a.py:")


def test_command_exits_non_zero_on_a_violation(tmp_path, capsys):
    plant(tmp_path, "contract/dependencies.yaml", (lint_deps.ROOT / "contract/dependencies.yaml").read_text())
    assert lint_deps.main(["--root", str(tmp_path)]) == 0
    plant(tmp_path, "kit/a.py", "import lab\n")
    assert lint_deps.main(["--root", str(tmp_path)]) == 1
    assert "kit/a.py:1:" in capsys.readouterr().err


def test_command_fails_without_the_contract_list(tmp_path):
    assert lint_deps.main(["--root", str(tmp_path)]) == 1


def test_the_repository_passes():
    assert lint_deps.lint(lint_deps.ROOT, ALLOWED) == []
