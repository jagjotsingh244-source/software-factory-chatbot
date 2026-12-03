"""Log lines: every string is redacted before a line is written."""

from collections.abc import Mapping
from typing import TextIO

from contract.hashing import canonical_bytes, normalise
from contract.redactor import MARKS, redact
from contract.scanner import names_secret


def _clean(value: object, keep: tuple[str, ...]) -> object:
    if isinstance(value, str):
        return redact(value, keep)
    if isinstance(value, Mapping):
        # A value alone loses the context of its key, so a secret-named key hides it whole.
        return {
            redact(k, keep): MARKS["secret"] if v and isinstance(v, str) and names_secret(k) else _clean(v, keep)
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [_clean(v, keep) for v in value]
    return value


def redacted_json_line(record: Mapping, keep: tuple[str, ...] = ()) -> str:
    """Canonical compact JSON of `record` with every string redacted, ending in LF.

    A value with no canonical form raises `contract.hashing.CanonicalError`.
    """
    plain = normalise(record)  # raises CanonicalError before any redaction work
    keep = (keep,) if isinstance(keep, str) else tuple(keep)  # a generator would run out
    return canonical_bytes(_clean(plain, keep)).decode("utf-8") + "\n"


def write_log_line(stream: TextIO, record: Mapping, keep: tuple[str, ...] = ()) -> None:
    stream.write(redacted_json_line(record, keep))
