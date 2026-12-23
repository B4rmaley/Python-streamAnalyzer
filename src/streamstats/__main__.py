"""CLI пакета streamstats"""
from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

from .analysis import DEFAULT_TOP_N, Stats
from .errors import CliConfigError, InvalidEventError, StreamStatsError
from .parsers import apply_filters, iter_events, supported_formats
from .report import write_csv_report, write_json_report

logger = logging.getLogger("streamstats")


def _parse_ts(value: str) -> datetime:
    """Разобрать timestamp из --since/--until"""
    try:
        return datetime.fromisoformat(value)
    except ValueError as exc:
        raise CliConfigError(f"invalid --since/--until timestamp: {value!r}") from exc


def build_parser() -> argparse.ArgumentParser:
    """Собрать argparse-парсер CLI"""
    p = argparse.ArgumentParser(prog="streamstats", description="Streaming log analyzer")
    sub = p.add_subparsers(dest="command", required=True)

    analyze = sub.add_parser("analyze", help="analyze input files")
    analyze.add_argument("inputs", nargs="+", type=Path, help="input files")
    analyze.add_argument("--format", required=True, choices=supported_formats())
    analyze.add_argument("--output", type=Path, required=True)
    analyze.add_argument("--report-format", choices=["json", "csv"], default="json")
    analyze.add_argument("--skip-invalid", action="store_true")
    analyze.add_argument("--since", type=str, default=None)
    analyze.add_argument("--until", type=str, default=None)
    analyze.add_argument("--level", action="append", default=None)
    analyze.add_argument("--source", action="append", default=None)
    analyze.add_argument(
        "--top-n",
        type=int,
        default=DEFAULT_TOP_N,
        help=f"number of top error sources (default: {DEFAULT_TOP_N})",
    )
    return p


def _iter_file_events(path, fmt, skip_invalid, file_index, on_skip):
    """Лениво отдавать события одного файла"""
    with path.open("r", encoding="utf-8", newline="") as fh:
        yield from iter_events(
            fh, fmt, skip_invalid=skip_invalid, on_invalid=on_skip
        )


def run_analyze(args: argparse.Namespace) -> int:
    """Выполнить команду analyze; вернуть код выхода"""
    min_ts = _parse_ts(args.since) if args.since else None
    max_ts = _parse_ts(args.until) if args.until else None
    levels = set(args.level) if args.level else None
    sources = set(args.source) if args.source else None

    total_stats = Stats()

    for file_index, path in enumerate(args.inputs, start=1):
        if not path.is_file():
            raise CliConfigError(f"input file not found: {path}")

        file_stats = Stats()

        def on_skip(msg: str, fi=file_index, p=path, st=file_stats) -> None:
            logger.warning("file %d (%s): skipped %s", fi, p, msg)
            st.skipped += 1

        events = _iter_file_events(
            path, args.format, args.skip_invalid, file_index, on_skip
        )
        filtered = apply_filters(
            events, min_ts=min_ts, max_ts=max_ts, levels=levels, sources=sources
        )
        try:
            for ev in filtered:
                file_stats.add(ev)
        except InvalidEventError as exc:
            print(f"ERROR: file {file_index} ({path}): {exc}", file=sys.stderr)
            return 2
        total_stats.merge(file_stats)

    if args.report_format == "csv":
        write_csv_report(total_stats, args.output, top_n=args.top_n)
    else:
        write_json_report(total_stats, args.output, top_n=args.top_n)
    return 0


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI"""
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2

    if args.command == "analyze":
        try:
            return run_analyze(args)
        except CliConfigError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        except StreamStatsError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())