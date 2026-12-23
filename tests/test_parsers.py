import io

import pytest

from streamstats.errors import InvalidEventError
from streamstats.parsers import iter_events, parse_csv, parse_jsonl

JSONL_OK = (
    '{"timestamp":"2008-11-05T04:30:00","level":"INFO","source":"app","message":"hello"}\n'
    '{"timestamp":"2008-11-05T04:31:00","level":"ERROR","source":"db","message":"oops"}\n'
)

JSONL_BAD = (
    '{"timestamp":"2008-11-05T04:30:00","level":"INFO","source":"app","message":"hello"}\n'
    "not json at all\n"
)

CSV_OK = (
    "timestamp,level,source,message\n"
    "2008-11-05T04:30:00,INFO,app,hello\n"
    "2008-11-05T04:31:00,ERROR,db,oops\n"
)

CSV_BAD = (
    "timestamp,level,source,message\n"
    "2008-11-05T04:30:00,INFO,app,hello\n"
    "bad,INFO,app,hello\n"
)


def test_jsonl_ok():
    events = list(parse_jsonl(io.StringIO(JSONL_OK)))
    assert len(events) == 2
    assert events[0].source == "app"
    assert events[1].level == "ERROR"


def test_jsonl_bad_raises():
    with pytest.raises(InvalidEventError):
        list(parse_jsonl(io.StringIO(JSONL_BAD)))


def test_csv_ok():
    events = list(parse_csv(io.StringIO(CSV_OK)))
    assert len(events) == 2
    assert events[1].level == "ERROR"


def test_csv_bad_raises():
    with pytest.raises(InvalidEventError):
        list(parse_csv(io.StringIO(CSV_BAD)))


def test_skip_invalid_jsonl():
    skipped = []
    events = list(
        iter_events(
            io.StringIO(JSONL_BAD),
            "jsonl",
            skip_invalid=True,
            on_invalid=skipped.append,
        )
    )
    assert len(events) == 1
    assert len(skipped) == 1


def test_skip_invalid_csv():
    skipped = []
    events = list(
        iter_events(
            io.StringIO(CSV_BAD), "csv", skip_invalid=True, on_invalid=skipped.append
        )
    )
    assert len(events) == 1
    assert len(skipped) == 1