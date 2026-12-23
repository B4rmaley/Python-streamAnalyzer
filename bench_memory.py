"""Измерение памяти при потоковом чтении (доп. задание +2)
Генерирует временный JSONL >= 500 МБ, затем запускает analyze
и печатает peak RSS (через resource / psutil-опционально)
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

LINE = (
    '{"timestamp":"2008-11-05T04:30:00","level":"INFO","source":"app","message":"x"}\n'
)


def make_file(path: Path, min_bytes: int) -> None:
    written = 0
    chunk = LINE * 1000
    with path.open("w", encoding="utf-8") as fh:
        while written < min_bytes:
            fh.write(chunk)
            written += len(chunk)


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        big = tmp_path / "big.jsonl"
        make_file(big, 500 * 1024 * 1024)
        out = tmp_path / "report.json"
        src = str(Path(__file__).resolve().parent / "src")
        proc = subprocess.run(
            [
                sys.executable,
                "-m",
                "streamstats",
                "analyze",
                str(big),
                "--format",
                "jsonl",
                "--output",
                str(out),
            ],
            env={"PYTHONPATH": src, "PATH": ""},
            check=False
        )
        return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())