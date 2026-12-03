"""Time is ISO 8601 UTC everywhere, written as `2026-12-03T10:15:30Z`."""

import re
from datetime import UTC, datetime

_ISO_UTC = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,6})?(Z|\+00:00)")


def format_utc(moment: datetime) -> str:
    """Write an aware datetime as ISO 8601 UTC, to whole seconds."""
    if moment.utcoffset() is None:
        raise ValueError("a time without a time zone cannot be converted to UTC")
    return moment.astimezone(UTC).replace(tzinfo=None).isoformat(timespec="seconds") + "Z"


def utc_now() -> str:
    return format_utc(datetime.now(UTC))


def parse_utc(text: str) -> datetime:
    """Read an ISO 8601 UTC time. Local times and other offsets are refused."""
    if not _ISO_UTC.fullmatch(text):
        raise ValueError(f"not an ISO 8601 UTC time: {text!r}")
    return datetime.fromisoformat(text)
