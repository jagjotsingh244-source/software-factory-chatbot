import hashlib

import pytest

from contract.artifacts import load_document
from contract.hashing import CanonicalError, canonical_bytes, content_hash, settings_hash

DATA = {"b": [1, 2.5, None, True], "a": {"note": "one\ntwo", "day": "2026-12-03"}, "é": "ü"}


def test_canonical_form_is_compact_sorted_utf8():
    assert canonical_bytes({"b": 1, "a": "é\r\n"}) == '{"a":"é\\n","b":1}'.encode()
    assert content_hash({"a": 1}) == hashlib.sha256(b'{"a":1}').hexdigest()


def test_key_order_does_not_matter():
    reordered = {"é": "ü", "a": {"day": "2026-12-03", "note": "one\ntwo"}, "b": [1, 2.5, None, True]}
    assert content_hash(reordered) == content_hash(DATA)


@pytest.mark.parametrize("ending", ["\r\n", "\r"])
def test_line_endings_do_not_matter(ending):
    changed = {**DATA, "a": {**DATA["a"], "note": f"one{ending}two"}}
    assert content_hash(changed) == content_hash(DATA)


def test_yaml_with_crlf_and_unquoted_date_hashes_like_the_data(tmp_path):
    path = tmp_path / "data.yaml"
    text = "é: ü\nb: [1, 2.5, null, true]\na:\n  day: 2026-12-03\n  note: |-\n    one\n    two\n"
    path.write_bytes(text.replace("\n", "\r\n").encode())
    assert content_hash(load_document(path)) == content_hash(DATA)


def test_different_data_hashes_differently():
    assert content_hash({"a": 1}) != content_hash({"a": 2})
    assert content_hash({"a": 1}) != content_hash({"a": "1"})
    assert content_hash({"a": True}) != content_hash({"a": 1})


def test_settings_and_content_hashes_are_separate():
    assert settings_hash({"b": 1, "a": 2}) == settings_hash({"a": 2, "b": 1})
    assert settings_hash(DATA) != content_hash(DATA)


def test_the_settings_hash_is_pinned():
    expected = hashlib.sha256(b'dark-factory:settings\n{"a":1}').hexdigest()
    assert settings_hash({"a": 1}) == expected


def test_settings_must_be_a_mapping():
    with pytest.raises(CanonicalError):
        settings_hash([1])


def _containing_itself():
    value = []
    value.append(value)
    return {"loop": value}


@pytest.mark.parametrize(
    ("value", "field"),
    [
        ({"a": {"b": [0, float("nan")]}}, "a.b[1]"),
        ({"a": float("inf")}, "a"),
        ({"a": {1: "x"}}, "a"),
        ({"a": {1, 2}}, "a"),
        ({"a": b"bytes"}, "a"),
        ({"a": "\ud800"}, "a"),
        ({"x\r\n": 1, "x\n": 2}, "x\n"),
        (_containing_itself(), "loop[0]"),
    ],
)
def test_values_without_a_canonical_form_are_refused_by_field(value, field):
    with pytest.raises(CanonicalError) as caught:
        content_hash(value)
    assert caught.value.field == field


def test_a_value_used_twice_is_not_a_loop():
    shared = [1]
    assert content_hash({"a": shared, "b": shared}) == content_hash({"a": [1], "b": [1]})
