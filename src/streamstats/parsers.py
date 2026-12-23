"""Парсеры входных форматов и registry парсер-функций"""
from __future__ import annotations

import csv
import json
import logging
from collections.abc import Callable, Iterable, Iterator
from typing import TextIO

from .errors import InvalidEventError, UnsupportedFormatError
from .models import Event, parse_event

logger = logging.getLogger("streamstats.parsers")

ParserFactory = Callable[[TextIO], Iterator[Event]]
_PARSERS: dict[str, ParserFactory] = {}


def register_parser(name: str) -> Callable[[ParserFactory], ParserFactory]:
    """Декоратор: зарегистрировать парсер под именем формата"""

    def decorator(func: ParserFactory) -> ParserFactory:
        _PARSERS[name.lower()] = func
        return func

    return decorator


def get_parser(name: str) -> ParserFactory:
    """Найти парсер по имени формата"""
    try:
        return _PARSERS[name.lower()]
    except KeyError as exc:
        raise UnsupportedFormatError(f"unsupported format: {name!r}") from exc


def supported_formats() -> list[str]:
    """Список зарегистрированных форматов"""
    return sorted(_PARSERS)


@register_parser("jsonl")
def parse_jsonl(stream: TextIO) -> Iterator[Event]:
    """Построчно читать JSONL и отдавать Event"""
    for lineno, line in enumerate(stream, start=1):
        line = line.strip()
        if not line:
            continue
        try:
            raw = json.loads(line)
        except json.JSONDecodeError as exc:
            raise InvalidEventError(
                f"line {lineno}: invalid JSON: {exc.msg}"
            ) from exc
        try:
            yield parse_event(raw)
        except InvalidEventError as exc:
            raise InvalidEventError(f"line {lineno}: {exc}") from exc


@register_parser("csv")
def parse_csv(stream: TextIO) -> Iterator[Event]:
    """Построчно читать CSV с заголовком и отдавать Event"""
    reader = csv.DictReader(stream)
    if reader.fieldnames is None:
        raise InvalidEventError("CSV has no header row")
    for lineno, row in enumerate(reader, start=2):
        try:
            yield parse_event(row)
        except InvalidEventError as exc:
            raise InvalidEventError(f"line {lineno}: {exc}") from exc


def _report_invalid(on_invalid: Callable[[str], None] | None, message: str) -> None:
    """Сообщить о пропущенной строке: колбэк или WARNING в лог"""
    if on_invalid is not None:
        on_invalid(message)
    else:
        logger.warning("skipped invalid line: %s", message)


def iter_events(
    stream: TextIO,
    fmt: str,
    *,
    skip_invalid: bool = False,
    on_invalid: Callable[[str], None] | None = None,
) -> Iterator[Event]:
    """Ленивый итератор событий с опциональным пропуском ошибочных строк"""
    factory = get_parser(fmt)
    if not skip_invalid:
        yield from factory(stream)
        return
    yield from _iter_skip_invalid(stream, fmt, factory, on_invalid)


def _iter_skip_invalid(
    stream: TextIO,
    fmt: str,
    factory: ParserFactory,
    on_invalid: Callable[[str], None] | None,
) -> Iterator[Event]:
    """Построчный проход с перехватом ошибок (базовые парсеры падают на первой же)"""
    fmt_l = fmt.lower()
    if fmt_l == "jsonl":
        for lineno, line in enumerate(stream, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                raw = json.loads(line)
                yield parse_event(raw)
            except (json.JSONDecodeError, InvalidEventError) as exc:
                _report_invalid(on_invalid, f"line {lineno}: {exc}")
    elif fmt_l == "csv":
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise InvalidEventError("CSV has no header row")
        for lineno, row in enumerate(reader, start=2):
            try:
                yield parse_event(row)
            except InvalidEventError as exc:
                _report_invalid(on_invalid, f"line {lineno}: {exc}")
    else:
        yield from factory(stream)


def apply_filters(
    events: Iterable[Event],
    *,
    min_ts=None,
    max_ts=None,
    levels: set[str] | None = None,
    sources: set[str] | None = None,
) -> Iterator[Event]:
    """Лениво фильтровать события по времени, уровню и источнику"""
    for ev in events:
        if min_ts is not None and ev.timestamp < min_ts:
            continue
        if max_ts is not None and ev.timestamp > max_ts:
            continue
        if levels is not None and ev.level not in levels:
            continue
        if sources is not None and ev.source not in sources:
            continue
        yield ev