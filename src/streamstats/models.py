"""Модель события и её валидация"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .errors import InvalidEventError, InvalidTimestampError

VALID_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})


@dataclass(frozen=True, slots=True)
class Event:
    timestamp: datetime
    level: str
    source: str
    message: str


def _parse_timestamp(raw: object) -> datetime:
    """Разобрать ISO 8601 timestamp или бросить InvalidTimestampError"""
    if not isinstance(raw, str) or not raw:
        raise InvalidTimestampError(
            f"field 'timestamp': must be a non-empty string, got {raw!r}"
        )
    try:
        return datetime.fromisoformat(raw)
    except ValueError as exc:
        raise InvalidTimestampError(
            f"field 'timestamp': invalid ISO 8601: {raw!r}"
        ) from exc


def parse_event(raw: dict[str, object]) -> Event:
    """Собрать Event из словаря, проверив обязательные поля"""
    if not isinstance(raw, dict):
        raise InvalidEventError(f"event must be a mapping, got {type(raw).__name__}")

    missing = [f for f in ("timestamp", "level", "source", "message") if f not in raw]
    if missing:
        raise InvalidEventError(f"missing required field(s): {', '.join(missing)}")

    timestamp = _parse_timestamp(raw["timestamp"])

    level = raw["level"]
    if not isinstance(level, str) or level not in VALID_LEVELS:
        raise InvalidEventError(f"field 'level': invalid value {level!r}")

    source = raw["source"]
    if not isinstance(source, str) or not source.strip():
        raise InvalidEventError(f"field 'source': must be non-empty string, got {source!r}")

    message = raw["message"]
    if not isinstance(message, str):
        raise InvalidEventError(
            f"field 'message': must be a string, got {type(message).__name__}"
        )

    return Event(timestamp=timestamp, level=level, source=source, message=message)