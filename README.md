# Python-streamAnalyzer
laba parser
Потоковый анализатор логов CSV/JSONL.

## Установка

```bash
pip install -e .

# CLI
# python -m streamstats analyze input.jsonl --format jsonl --output report.json
# python -m streamstats analyze a.csv b.csv --format csv --output report.json --report-format csv
# python -m streamstats analyze input.jsonl --format jsonl --output r.json --skip-invalid
# python -m streamstats analyze input.jsonl --format jsonl --output r.json --top-n 3



# тесты
# python -m pytest
# ruff check .
# python -m streamstats --help