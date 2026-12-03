"""Secret scanner shared by commits, logs and bundles.

It reports where a secret is, never what it is: a finding holds the pattern ID, the
line and column (both from 1) and the length. No finding, repr or error carries
matched text. Changing any pattern changes `scanner_hash()`.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from contract.hashing import content_hash

SCANNER_VERSION = "2"

_PRIVATE_KEY = r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"
_ASSIGNED_WORDS = r"(?:password|passwd|secret(?:[_-]access)?(?:[_-]?key)?|token|api[_-]?key)"

# (pattern ID, regex, flags, group holding the secret or None for the whole match).
# Order matters: when matches overlap, the earlier entry wins.
PATTERNS: tuple[tuple[str, str, int, str | None], ...] = (
    (
        "private-key-block",
        _PRIVATE_KEY
        + r"(?:[\s\S]*?-----END (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----|[A-Za-z0-9+/=\s]*)",
        0,
        None,
    ),
    ("aws-access-key", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b", 0, None),
    ("github-token", r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})", 0, None),
    ("slack-token", r"\bxox[abprs]-[A-Za-z0-9-]{10,}", 0, None),
    ("stripe-key", r"\b[sr]k_(?:live|test)_[A-Za-z0-9]{16,}", 0, None),
    ("google-api-key", r"\bAIza[0-9A-Za-z_-]{35}", 0, None),
    ("anthropic-key", r"\bsk-ant-[A-Za-z0-9_-]{20,}", 0, None),
    ("openai-key", r"\bsk-(?!ant-)(?:proj-)?[A-Za-z0-9_-]{20,}", 0, None),
    (
        "jwt",
        r"\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}",
        0,
        None,
    ),
    ("bearer-token", r"\bbearer\s+[A-Za-z0-9._~+/=-]{20,}", re.IGNORECASE, None),
    (
        "assigned-secret",
        _ASSIGNED_WORDS + r"""["']?\s*[:=]\s*["']?(?!\[[a-z]+ removed\])(?P<secret>[^\s"',;]{4,})""",
        re.IGNORECASE,
        "secret",
    ),
)
_COMPILED = tuple((pid, re.compile(rx, flags), group) for pid, rx, flags, group in PATTERNS)


@dataclass(frozen=True)
class Finding:
    pattern_id: str
    line: int
    column: int
    length: int


class ScanError(OSError):
    """A file could not be scanned. Never names matched text."""


def names_secret(key: str) -> bool:
    """True when a field name says its value is a secret, such as `db_password`."""
    return re.search(_ASSIGNED_WORDS + r"$", key, re.IGNORECASE) is not None


def secret_spans(text: str) -> list[tuple[str, int, int]]:
    """(pattern ID, start, end) of each secret, without overlaps, in text order."""
    found = []
    for rank, (pid, regex, group) in enumerate(_COMPILED):
        for match in regex.finditer(text):
            start, end = match.span(group or 0)
            found.append((start, rank, end, pid))
    found.sort()
    spans: list[tuple[str, int, int]] = []
    for start, _, end, pid in found:
        if spans and start < spans[-1][2]:
            continue
        spans.append((pid, start, end))
    return spans


def scan_text(text: str) -> list[Finding]:
    findings = []
    for pid, start, end in secret_spans(text):
        line = text.count("\n", 0, start) + 1
        column = start - (text.rfind("\n", 0, start) + 1) + 1
        findings.append(Finding(pid, line, column, end - start))
    return findings


def scan_file(path: str | Path) -> list[Finding]:
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as error:
        raise ScanError(f"cannot read the file: {type(error).__name__}") from None
    return scan_text(text)


def scanner_hash() -> str:
    return content_hash(
        {
            "version": SCANNER_VERSION,
            "patterns": [
                {"id": pid, "regex": rx, "flags": int(flags), "group": group}
                for pid, rx, flags, group in PATTERNS
            ],
        }
    )
