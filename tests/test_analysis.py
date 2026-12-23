from datetime import datetime

from streamstats.analysis import Stats, analyze
from streamstats.models import Event


def _ev(ts, level, source):
    return Event(
        timestamp=datetime.fromisoformat(ts),
        level=level,
        source=source,
        message="m",
    )


def test_empty():
    s = analyze([])
    assert s.total == 0
    assert s.first_ts is None
    assert s.last_ts is None


def test_counts_and_bounds():
    events = [
        _ev("2008-11-05T04:30:00", "INFO", "a"),
        _ev("2008-11-06T04:30:00", "ERROR", "b"),
        _ev("2008-11-07T04:30:00", "CRITICAL", "b"),
    ]
    s = analyze(events)
    assert s.total == 3
    assert s.by_level["ERROR"] == 1
    assert s.by_source["b"] == 2
    assert s.top_error_sources() == [("b", 2)]
    assert s.first_ts == datetime.fromisoformat("2008-11-05T04:30:00")
    assert s.last_ts == datetime.fromisoformat("2008-11-07T04:30:00")


def test_merge():
    a = Stats()
    a.add(_ev("2008-11-05T04:30:00", "INFO", "x"))
    b = Stats()
    b.add(_ev("2008-12-05T04:30:00", "ERROR", "y"))
    a.merge(b)
    assert a.total == 2
    assert a.first_ts == datetime.fromisoformat("2008-11-05T04:30:00")
    assert a.last_ts == datetime.fromisoformat("2008-12-05T04:30:00")