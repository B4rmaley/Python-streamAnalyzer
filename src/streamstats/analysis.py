# lab_02/src/streamstats/analysis.py
"""Статистика по потоку событий"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime

from .models import Event

DEFAULT_TOP_N = 5


@dataclass
class Stats:
    """Агрегат по событиям: счётчики и границы времени (O(1) по числу событий)"""

    total: int = 0
    by_level: Counter[str] = field(default_factory=Counter)
    by_source: Counter[str] = field(default_factory=Counter)
    error_sources: Counter[str] = field(default_factory=Counter)
    first_ts: datetime | None = None
    last_ts: datetime | None = None
    skipped: int = 0

    def add(self, ev: Event) -> None:
        """Учесть одно событие"""
        self.total += 1
        self.by_level[ev.level] += 1
        self.by_source[ev.source] += 1
        if ev.level in ("ERROR", "CRITICAL"):
            self.error_sources[ev.source] += 1
        if self.first_ts is None or ev.timestamp < self.first_ts:
            self.first_ts = ev.timestamp
        if self.last_ts is None or ev.timestamp > self.last_ts:
            self.last_ts = ev.timestamp

    def merge(self, other: Stats) -> None:
        """Слить статистику другого файла в текущую"""
        self.total += other.total
        self.by_level.update(other.by_level)
        self.by_source.update(other.by_source)
        self.error_sources.update(other.error_sources)
        self.skipped += other.skipped
        if other.first_ts is not None and (
            self.first_ts is None or other.first_ts < self.first_ts
        ):
            self.first_ts = other.first_ts
        if other.last_ts is not None and (
            self.last_ts is None or other.last_ts > self.last_ts
        ):
            self.last_ts = other.last_ts

    def top_error_sources(self, n: int = DEFAULT_TOP_N) -> list[tuple[str, int]]:
        """Top-N источников ошибок; при равных count — по source"""
        items = sorted(self.error_sources.items(), key=lambda kv: (-kv[1], kv[0]))
        return items[:n]


def analyze(events: Iterable[Event]) -> Stats:
    """Посчитать статистику по потоку событий"""
    stats = Stats()
    for ev in events:
        stats.add(ev)
    return stats