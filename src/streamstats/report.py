"""Формирование отчёта в JSON и CSV из уже посчитанной статистики"""
from __future__ import annotations

import csv
import io
import json
from pathlib import Path

from .analysis import DEFAULT_TOP_N, Stats


def build_report_dict(stats: Stats, *, top_n: int = DEFAULT_TOP_N) -> dict:
    """Собрать словарь отчёта из Stats"""
    return {
        "total_events": stats.total,
        "by_level": dict(sorted(stats.by_level.items())),
        "by_source": dict(sorted(stats.by_source.items())),
        "top_error_sources": [
            {"source": s, "count": c} for s, c in stats.top_error_sources(top_n)
        ],
        "first_timestamp": stats.first_ts.isoformat() if stats.first_ts else None,
        "last_timestamp": stats.last_ts.isoformat() if stats.last_ts else None,
        "skipped_invalid": stats.skipped,
    }


def write_json_report(
    stats: Stats, output: Path, *, top_n: int = DEFAULT_TOP_N
) -> None:
    """Записать JSON-отчёт"""
    payload = build_report_dict(stats, top_n=top_n)
    output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def write_csv_report(
    stats: Stats, output: Path, *, top_n: int = DEFAULT_TOP_N
) -> None:
    """Записать CSV-отчёт из той же Stats, без пересчёта"""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["metric", "key", "value"])
    writer.writerow(["total_events", "", stats.total])
    for level, count in sorted(stats.by_level.items()):
        writer.writerow(["by_level", level, count])
    for source, count in sorted(stats.by_source.items()):
        writer.writerow(["by_source", source, count])
    for source, count in stats.top_error_sources(top_n):
        writer.writerow(["top_error_source", source, count])
    writer.writerow(
        ["first_timestamp", "", stats.first_ts.isoformat() if stats.first_ts else ""]
    )
    writer.writerow(
        ["last_timestamp", "", stats.last_ts.isoformat() if stats.last_ts else ""]
    )
    writer.writerow(["skipped_invalid", "", stats.skipped])
    output.write_text(buf.getvalue(), encoding="utf-8")