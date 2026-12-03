from datetime import UTC, datetime, timedelta, timezone

import pytest

from contract.timefmt import format_utc, parse_utc, utc_now


def test_other_zones_are_converted_to_utc():
    local = datetime(2026, 12, 3, 15, 45, 30, 999, tzinfo=timezone(timedelta(hours=5, minutes=30)))
    assert format_utc(local) == "2026-12-03T10:15:30Z"


def test_a_time_without_a_zone_is_refused():
    with pytest.raises(ValueError):
        format_utc(datetime(2026, 12, 3))


@pytest.mark.parametrize("text", ["2026-12-03T10:15:30Z", "2026-12-03T10:15:30.5+00:00"])
def test_utc_text_is_read(text):
    assert parse_utc(text).utcoffset() == timedelta(0)


@pytest.mark.parametrize(
    "text", ["2026-12-03T10:15:30", "2026-12-03T10:15:30+05:30", "2026-12-03", "2026-13-01T00:00:00Z"]
)
def test_other_text_is_refused(text):
    with pytest.raises(ValueError):
        parse_utc(text)


def test_now_round_trips():
    assert abs(parse_utc(utc_now()) - datetime.now(UTC)) < timedelta(seconds=5)
