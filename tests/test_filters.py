from datetime import datetime

from streamstats.models import Event
from streamstats.parsers import apply_filters


def _ev(ts, level, source):
    return Event(datetime.fromisoformat(ts), level, source, "m")


def test_filters():
    events = [
        _ev("2008-11-05T04:30:00", "INFO", "a"),
        _ev("2008-11-06T04:30:00", "ERROR", "b"),
        _ev("2008-11-07T04:30:00", "INFO", "a"),
    ]
    out = list(
        apply_filters(
            events,
            min_ts=datetime.fromisoformat("2008-11-06T04:30:00"),
            levels={"ERROR"},
        )
    )
    assert len(out) == 1 and out[0].source == "b"