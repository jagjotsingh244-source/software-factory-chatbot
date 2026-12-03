import json
import os
import stat
from enum import IntEnum

import pytest

from contract import artifacts
from contract.artifacts import (
    InvalidValueError,
    MissingSchemaVersionError,
    SchemaViolationError,
    UnknownSchemaError,
    UnreadableArtifactError,
    UnsupportedFormatError,
    load_document,
    read_artifact,
    write_artifact,
)
from contract.hashing import content_hash

GOOD = {
    "schema_version": 1,
    "constants": {
        "zeta": {"value": 2, "provisional": True, "reason": "line one\r\nline two é"},
        "alpha": {"value": [0.1, 0.9], "provisional": False, "evidence": "lab/evidence/x"},
    },
}


@pytest.mark.parametrize("name", ["c.json", "c.yaml", "c.yml"])
def test_write_validates_sorts_uses_lf_and_returns_the_hash(tmp_path, name):
    path = tmp_path / "new" / name
    digest = write_artifact(path, GOOD, "constants")
    raw = path.read_bytes()
    assert b"\r" not in raw
    assert raw.endswith(b"\n")
    text = raw.decode("utf-8")
    assert "é" in text
    assert text.index("alpha") < text.index("zeta")
    assert text.index("constants") < text.index("schema_version")
    assert digest == content_hash(GOOD) == content_hash(read_artifact(path, "constants"))
    assert os.listdir(path.parent) == [name]


def test_json_and_yaml_give_the_same_hash(tmp_path):
    first = write_artifact(tmp_path / "c.json", GOOD, "constants")
    second = write_artifact(tmp_path / "c.yaml", GOOD, "constants")
    assert first == second


def test_a_crlf_json_file_reads_with_the_same_hash(tmp_path):
    path = tmp_path / "c.json"
    path.write_bytes(json.dumps(GOOD, indent=2).replace("\n", "\r\n").encode())
    assert content_hash(read_artifact(path, "constants")) == content_hash(GOOD)


def _with_constant(**fields):
    return {"schema_version": 1, "constants": {"x": fields}}


BAD = [
    ({"constants": {}}, "constants", MissingSchemaVersionError, "schema_version"),
    ({"schema_version": "1", "constants": {}}, "constants", SchemaViolationError, "schema_version"),
    ({"schema_version": True, "constants": {}}, "constants", SchemaViolationError, "schema_version"),
    ({"schema_version": 99, "constants": {}}, "constants", UnknownSchemaError, "schema_version"),
    ({"schema_version": 1}, "no-such-schema", UnknownSchemaError, "schema"),
    ({"schema_version": 1}, "../constants", UnknownSchemaError, "schema"),
    ({"schema_version": 1}, "constants", SchemaViolationError, "constants"),
    ({"schema_version": 1, "constants": {}, "extra": 1}, "constants", SchemaViolationError, "extra"),
    (_with_constant(value=1), "constants", SchemaViolationError, "constants.x.provisional"),
    (_with_constant(value=1, provisional=True), "constants", SchemaViolationError, "constants.x.reason"),
    (
        _with_constant(value=1, provisional=False),
        "constants",
        SchemaViolationError,
        "constants.x.evidence",
    ),
    (
        _with_constant(value=float("nan"), provisional=True, reason="r"),
        "constants",
        InvalidValueError,
        "constants.x.value",
    ),
    ([1], "constants", SchemaViolationError, "$"),
    (
        {"schema_version": 1, "constants": {"Bad": {"value": 1, "provisional": True, "reason": "r"}}},
        "constants",
        SchemaViolationError,
        "constants.Bad",
    ),
    (
        _with_constant(value=1, provisional=True, reason="r", unit="ms"),
        "constants",
        SchemaViolationError,
        "constants.x.unit",
    ),
    (
        {
            "schema_version": 1,
            "records": [
                {
                    "kind": "tool",
                    "name": "t",
                    "version": "1",
                    "license": "MIT",
                    "terms": "http://example.org/terms",
                    "compatibility": "compatible",
                    "decision": "adopted",
                }
            ],
        },
        "license-records",
        SchemaViolationError,
        "records[0].terms",
    ),
]


@pytest.mark.parametrize(("data", "schema", "error", "field"), BAD)
@pytest.mark.parametrize("name", ["c.json", "c.yaml"])
def test_a_refused_artifact_changes_nothing(tmp_path, name, data, schema, error, field):
    existing = tmp_path / name
    existing.write_bytes(b"untouched")
    with pytest.raises(error) as caught:
        write_artifact(existing, data, schema)
    assert caught.value.field == field
    assert field in str(caught.value)
    assert existing.read_bytes() == b"untouched"
    with pytest.raises(error):
        write_artifact(tmp_path / "absent" / name, data, schema)
    assert os.listdir(tmp_path) == [name]


def test_a_failed_replace_keeps_the_old_file_and_leaves_no_temporary(tmp_path, monkeypatch):
    path = tmp_path / "c.json"
    path.write_bytes(b"untouched")

    def fail(*args):
        raise OSError("disk full")

    monkeypatch.setattr(artifacts.os, "replace", fail)
    with pytest.raises(OSError):
        write_artifact(path, GOOD, "constants")
    assert path.read_bytes() == b"untouched"
    assert os.listdir(tmp_path) == ["c.json"]


def test_unknown_file_type_is_refused(tmp_path):
    with pytest.raises(UnsupportedFormatError):
        write_artifact(tmp_path / "c.txt", GOOD, "constants")
    assert os.listdir(tmp_path) == []


@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("c.json", "{not json"),
        ("c.json", '{"schema_version": 1, "constants": {}, "constants": {}}'),
        ("c.json", '{"schema_version": 1, "constants": NaN}'),
        ("c.yaml", "schema_version: 1\nconstants: {}\nconstants: {}\n"),
        ("c.yaml", "a: [unclosed\n"),
        ("c.yaml", "a: !!python/object:os.system x\n"),
        ("c.yaml", "v: !!int ''\n"),
        ("c.yaml", "v: !!bool x\n"),
        ("c.yaml", "v: !!timestamp x\n"),
    ],
)
def test_unreadable_files_are_refused(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    with pytest.raises(UnreadableArtifactError):
        read_artifact(path, "constants")


def test_a_missing_file_is_refused(tmp_path):
    with pytest.raises(UnreadableArtifactError):
        read_artifact(tmp_path / "none.json", "constants")


def test_nan_in_a_yaml_file_is_refused_by_field(tmp_path):
    path = tmp_path / "c.yaml"
    path.write_text(
        "schema_version: 1\nconstants:\n  x: {value: .nan, provisional: true, reason: r}\n",
        encoding="utf-8",
    )
    with pytest.raises(InvalidValueError) as caught:
        read_artifact(path, "constants")
    assert caught.value.field == "constants.x.value"


@pytest.mark.parametrize("text", ["1e-3", "-2E+4", "1e5", "1.5e3"])
def test_a_yaml_number_with_an_exponent_is_a_number(tmp_path, text):
    path = tmp_path / "n.yaml"
    path.write_text(f"v: {text}\n", encoding="utf-8")
    value = load_document(path)["v"]
    assert type(value) is float and value == float(text)


def test_text_that_looks_like_an_exponent_number_stays_text(tmp_path):
    path = tmp_path / "c.yaml"
    data = _with_constant(value=1e-07, provisional=True, reason="1e-3")
    write_artifact(path, data, "constants")
    assert read_artifact(path, "constants") == data


def test_the_write_is_refused_if_yaml_would_not_read_it_back(tmp_path):
    path = tmp_path / "c.yaml"
    path.write_bytes(b"untouched")
    data = _with_constant(value=1, provisional=True, reason="a\x85b")
    with pytest.raises(InvalidValueError):
        write_artifact(path, data, "constants")
    assert path.read_bytes() == b"untouched"
    assert os.listdir(tmp_path) == ["c.yaml"]


@pytest.mark.skipif(os.name != "posix", reason="POSIX file modes")
def test_a_new_artifact_is_0644_and_a_rewrite_keeps_the_mode(tmp_path):
    path = tmp_path / "c.json"
    write_artifact(path, GOOD, "constants")
    assert stat.S_IMODE(path.stat().st_mode) == 0o644
    path.chmod(0o664)
    write_artifact(path, GOOD, "constants")
    assert stat.S_IMODE(path.stat().st_mode) == 0o664


class _Count(IntEnum):
    THREE = 3


class _Ratio(float):
    pass


def test_number_subclasses_are_written_as_plain_numbers(tmp_path):
    path = tmp_path / "c.yaml"
    data = _with_constant(value=[_Count.THREE, _Ratio(0.5)], provisional=True, reason="r")
    write_artifact(path, data, "constants")
    value = read_artifact(path, "constants")["constants"]["x"]["value"]
    assert value == [3, 0.5]
    assert [type(item) for item in value] == [int, float]


def test_a_json_file_with_a_byte_order_mark_is_read(tmp_path):
    path = tmp_path / "c.json"
    path.write_bytes(b"\xef\xbb\xbf" + json.dumps(GOOD).encode())
    assert content_hash(read_artifact(path, "constants")) == content_hash(GOOD)


def test_a_yaml_merge_key_with_an_override_is_read(tmp_path):
    path = tmp_path / "c.yaml"
    path.write_text(
        "schema_version: 1\nconstants:\n"
        "  base: &base {value: 1, provisional: true, reason: r}\n"
        "  other:\n    <<: *base\n    value: 2\n",
        encoding="utf-8",
    )
    constants = read_artifact(path, "constants")["constants"]
    assert constants["other"] == {"value": 2, "provisional": True, "reason": "r"}
