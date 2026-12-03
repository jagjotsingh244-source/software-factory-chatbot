import io
from pathlib import Path

import pytest
import yaml

from contract import redactor
from contract.artifacts import read_artifact
from contract.logline import write_log_line
from contract.redactor import MARKS, RedactorUnavailableError, redact, redactor_hash

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = yaml.safe_load((Path(__file__).parent / "fixtures" / "pii_fixture.yaml").read_text())
CONSTANTS = read_artifact(ROOT / "contract" / "constants.yaml", "constants")["constants"]


def test_each_kind_gets_its_typed_mark():
    text = (
        "Maria Gonzalez, 221 Baker Street, anna@example.com, 555-867-5309, "
        "4111 1111 1111 1111"
    )
    out = redact(text)
    for kind in MARKS.values():
        if kind != MARKS["secret"]:
            assert kind in out
    assert "Gonzalez" not in out and "Baker" not in out and "example.com" not in out


def test_keep_list_is_case_insensitive_and_exact():
    out = redact("Mail help@shop.example or bob@shop.example", keep=["HELP@shop.example"])
    assert "help@shop.example" in out
    assert "bob@" not in out and MARKS["email"] in out


def test_luhn_failure_is_not_a_card():
    out = redact("number 4111 1111 1111 1112 here")
    assert MARKS["card"] not in out and "4111 1111 1111 1112" in out


def test_secret_mark():
    secret = "".join(FIXTURE["secrets"][1]["parts"])
    assert redact(f"id {secret}") == "id " + MARKS["secret"]


def test_model_missing_fails_closed(monkeypatch):
    import spacy.util

    redactor._engine.cache_clear()
    monkeypatch.setattr(spacy.util, "is_package", lambda name: False)
    try:
        for text in ("Maria Gonzalez", "", "plain"):
            with pytest.raises(RedactorUnavailableError):
                redact(text)
    finally:
        redactor._engine.cache_clear()


def test_presidio_failure_fails_closed(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("secret detail")

    redactor._engine.cache_clear()
    monkeypatch.setattr("presidio_analyzer.AnalyzerEngine", boom)
    try:
        with pytest.raises(RedactorUnavailableError):
            redact("x")
    finally:
        redactor._engine.cache_clear()


@pytest.mark.parametrize(
    "name, value",
    [
        ("EMAIL_REGEX", "x"),
        ("MARKS", {}),
        ("ENTITY_MAPPING", {}),
        ("SCORE_THRESHOLD", -1),
        ("PHONE_DIGITS", (1, 2)),
        ("MODEL_VERSION", "0"),
        ("scanner_hash", lambda: "other"),
    ],
)
def test_hash_is_stable_and_covers_definition(monkeypatch, name, value):
    before = redactor_hash()
    assert before == redactor_hash()
    monkeypatch.setattr(redactor, name, value)
    assert redactor_hash() != before


@pytest.mark.parametrize("item", FIXTURE["pii"], ids=lambda item: item["redacted"][:30])
def test_fixture_item_is_redacted_whole(item):
    assert redact(item["text"]) == item["redacted"]


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Card 4111 1111 1111 1111 12/27", "Card [card removed] 12/27"),
        ("Card 4111 1111 1111 1111 123", "Card [card removed] 123"),
        ("Card 4111.1111.1111.1111", "Card [card removed]"),
        # A stretch reaching into the phone also passes Luhn; the marks merge.
        ("call 555-867-5309 4111 1111 1111 1111", "call [card removed]"),
        ("at 2026-12-03 14:22:05", "at 2026-12-03 14:22:05"),
        ("SECRET_KEY=abcdef123456", "SECRET_KEY=[secret removed]"),
        ("password=[secret removed]", "password=[secret removed]"),
    ],
)
def test_review_regressions(text, expected):
    assert redact(text) == expected


def test_overlap_bridging_two_spans_leaves_no_remainder(monkeypatch):
    spans = [("address", 0, 5), ("address", 10, 15), ("name", 3, 12)]
    monkeypatch.setattr(redactor, "_presidio_spans", lambda text: spans)
    assert redact("abcdefghijklmnopqrst") == "[address removed]pqrst"


def test_wrong_model_version_fails_closed(monkeypatch):
    redactor._engine.cache_clear()
    monkeypatch.setattr(redactor, "MODEL_VERSION", "0.0.0")
    try:
        with pytest.raises(RedactorUnavailableError, match="expected 0.0.0"):
            redact("x")
    finally:
        redactor._engine.cache_clear()


def test_analysis_failure_fails_closed_and_writes_nothing(monkeypatch):
    class Broken:
        def analyze(self, **kwargs):
            raise RuntimeError("Maria Gonzalez")

    monkeypatch.setattr(redactor, "_engine", lambda: Broken())
    stream = io.StringIO()
    with pytest.raises(RedactorUnavailableError) as caught:
        write_log_line(stream, {"m": "Maria Gonzalez"})
    assert "Gonzalez" not in str(caught.value) and stream.getvalue() == ""


def test_fixture_recall_and_false_alarm_rates():
    expected = missed = 0
    for item in FIXTURE["secrets"]:
        secret = "".join(item["parts"])
        out = redact(item["template"].replace("{s}", secret))
        expected += 1
        missed += secret in out
        assert secret not in out, f"missed planted secret {item['id']}"
    for item in FIXTURE["pii"]:
        out = redact(item["text"])
        for values in item["expect"].values():
            for value in values:
                expected += 1
                missed += value in out
    recall = 1 - missed / expected
    clean = FIXTURE["clean"]
    false_alarms = sum(redact(text) != text for text in clean)
    rate = false_alarms / len(clean)
    assert recall >= CONSTANTS["redactor_min_recall"]["value"], recall
    assert rate <= CONSTANTS["redactor_max_false_alarm_rate"]["value"], rate


def test_targets_are_provisional():
    for name in ("redactor_min_recall", "redactor_max_false_alarm_rate"):
        assert CONSTANTS[name]["provisional"] is True
        assert CONSTANTS[name]["reason"] == "until Story 10.7"


def test_keep_list_never_exempts_a_secret():
    secret = "ghp_" + "a1B2c3D4" * 5
    assert secret not in redact(f"token {secret}", keep=[secret])


def test_keep_list_accepts_a_bare_string():
    assert "help@shop.example" in redact("Mail help@shop.example", keep="help@shop.example")


def test_partial_overlap_leaves_no_remainder(monkeypatch):
    from contract import redactor

    monkeypatch.setattr(redactor, "_presidio_spans", lambda text: [("address", 0, 12), ("name", 8, 20)])
    out = redactor.redact("abcdefghijklmnopqrst")
    assert out == "[address removed]"


def test_unterminated_private_key_is_covered():
    from contract.scanner import scan_text

    body = "MIIEvQIBADANBgkqhkiG9w0BAQEFAASC"
    text = "-----BEGIN " + "PRIVATE KEY-----\n" + body
    findings = scan_text(text)
    assert findings and findings[0].length == len(text)
