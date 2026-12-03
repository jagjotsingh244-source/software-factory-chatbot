import io
import json

import pytest

from contract import logline
from contract.hashing import CanonicalError
from contract.logline import redacted_json_line, write_log_line
from contract.redactor import MARKS


def test_nested_strings_are_redacted_and_line_is_canonical():
    record = {"b": 1, "a": {"msg": ["mail anna@example.com", "Maria Gonzalez"], "n": None}}
    line = redacted_json_line(record)
    assert line.endswith("\n") and line.count("\n") == 1
    assert "anna@" not in line and "Gonzalez" not in line
    parsed = json.loads(line)
    assert parsed["a"]["msg"][0] == f"mail {MARKS['email']}"
    assert line.startswith('{"a":')


def test_keep_list_applies():
    assert "help@x.example" in redacted_json_line({"m": "help@x.example"}, keep=("help@x.example",))


def test_non_json_value_raises_canonical_error_and_writes_nothing():
    stream = io.StringIO()
    with pytest.raises(CanonicalError):
        write_log_line(stream, {"x": object()})
    assert stream.getvalue() == ""


def test_write_runs_redactor_first(monkeypatch):
    calls = []
    monkeypatch.setattr(logline, "redact", lambda text, keep=(): calls.append(text) or "R")
    stream = io.StringIO()
    write_log_line(stream, {"k": "anna@example.com"})
    assert stream.getvalue() == '{"R":"R"}\n'
    assert "anna@example.com" in calls


def test_secret_named_key_hides_its_value():
    line = redacted_json_line({"db_password": "hunter2-long", "max_tokens": "many"})
    assert "hunter2" not in line
    assert json.loads(line) == {"db_password": MARKS["secret"], "max_tokens": "many"}


def test_keep_generator_applies_to_every_string():
    line = redacted_json_line({"a": "help@x.example", "b": "help@x.example"}, keep=(k for k in ["help@x.example"]))
    assert line.count("help@x.example") == 2
