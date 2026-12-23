# streamstats

Потоковый анализатор логов CSV/JSONL.

## Установка

```
pip install -e .
```

## CLI

```
python -m streamstats analyze input.jsonl --format jsonl --output report.json
python -m streamstats analyze a.csv b.csv --format csv --output report.json --report-format csv
python -m streamstats analyze input.jsonl --format jsonl --output r.json --skip-invalid
python -m streamstats analyze input.jsonl --format jsonl --output r.json --top-n 3
```

Флаги: `inputs`, `--format csv|jsonl`, `--output PATH`, `--report-format json|csv` (по умолчанию `json`), `--skip-invalid`, `--since/--until ISO`, `--level` (повторяемый), `--source` (повторяемый), `--top-n N` (по умолчанию 5).

## Модель события

```
timestamp: ISO 8601
level: DEBUG | INFO | WARNING | ERROR | CRITICAL
source: непустая строка
message: строка
```

## Ошибочные строки

- По умолчанию: остановка, вывод номера файла и строки, код `2`.
- `--skip-invalid`: строка пропускается с WARNING, счётчик `skipped_invalid` в отчёте.

## Исключения

`StreamStatsError` (базовое), `UnsupportedFormatError`, `InvalidEventError`, `InvalidTimestampError` (наследник `InvalidEventError`), `CliConfigError`.

## Дополнительно

- Ленивые фильтры по времени, уровню, источнику.
- Registry парсеров: `streamstats.parsers.register_parser("myfmt")`.
- CSV-отчёт из уже посчитанной статистики (`--report-format csv`).
- Top-N: `--top-n`, ранжирование в `Stats.top_error_sources`.

## Потоковость и память

Парсеры — генераторы, читают файл построчно через `TextIO`, отдают по одному `Event`. События не накапливаются.

`Stats` хранит `total`, `by_level`, `by_source`, `error_sources` (Counter по уникальным значениям), `first_ts`, `last_ts`, `skipped`. Память — O(1) по числу событий и O(U) по уникальным источникам. Файлы обрабатываются последовательно через `total_stats.merge(file_stats)`.

Бенчмарк ≥500 МБ: `python bench_memory.py`.

## Тесты

```
python -m pytest
ruff check .
python -m streamstats --help
```