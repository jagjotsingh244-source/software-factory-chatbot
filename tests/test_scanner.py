from pathlib import Path

import pytest
import yaml

from contract import scanner
from contract.scanner import Finding, ScanError, scan_file, scan_text, scanner_hash

FIXTURE = yaml.safe_load((Path(__file__).parent / "fixtures" / "pii_fixture.yaml").read_text())


def planted(item):
    secret = "".join(item["parts"])
    return secret, item["template"].replace("{s}", secret)


@pytest.mark.parametrize("item", FIXTURE["secrets"], ids=lambda i: i["id"])
def test_every_planted_secret_is_found_without_its_value(item):
    secret, text = planted(item)
    found = scan_text("first line\n" + text)
    assert [f.pattern_id for f in found] == [item["id"]]
    finding = found[0]
    assert finding.line == 2
    start = (text.index(secret) if item["id"] != "private-key-block" else 0) + 1
    assert finding.column == start
    assert finding.length == len(secret)
    assert secret not in repr(finding) and secret not in str(finding)


def test_clean_text_has_no_findings():
    assert scan_text("\n".join(FIXTURE["clean"])) == []


def test_findings_hold_only_location_fields():
    assert set(Finding.__dataclass_fields__) == {"pattern_id", "line", "column", "length"}


def test_scan_file_and_errors_do_not_leak(tmp_path):
    secret, text = planted(FIXTURE["secrets"][1])
    path = tmp_path / "f.txt"
    path.write_text(text)
    assert [f.pattern_id for f in scan_file(path)] == ["aws-access-key"]
    with pytest.raises(ScanError) as error:
        scan_file(tmp_path / "missing" / secret)
    assert secret not in str(error.value)


def test_hash_depends_on_patterns(monkeypatch):
    before = scanner_hash()
    assert before == scanner_hash()
    monkeypatch.setattr(scanner, "PATTERNS", scanner.PATTERNS[:-1])
    assert scanner_hash() != before
    assert scanner.SCANNER_VERSION
