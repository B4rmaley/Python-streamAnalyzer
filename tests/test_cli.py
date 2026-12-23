import json
import subprocess
import sys
from pathlib import Path

SRC = str(Path(__file__).resolve().parents[1] / "src")


def _run(*args):
    return subprocess.run(
        [sys.executable, "-m", "streamstats", *args],
        capture_output=True,
        text=True,
        env={"PYTHONPATH": SRC, "PATH": ""},
        check=False,
    )


def test_cli_jsonl(tmp_path):
    inp = tmp_path / "in.jsonl"
    inp.write_text(
        '{"timestamp":"2008-11-05T04:30:00","level":"INFO","source":"app","message":"h"}\n',
        encoding="utf-8",
    )
    out = tmp_path / "report.json"
    r = _run("analyze", str(inp), "--format", "jsonl", "--output", str(out))
    assert r.returncode == 0, r.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["total_events"] == 1

def test_cli_bad_exit_2(tmp_path):
    inp = tmp_path / "bad.jsonl"
    inp.write_text("not json\n", encoding="utf-8")
    out = tmp_path / "r.json"
    r = _run("analyze", str(inp), "--format", "jsonl", "--output", str(out))
    assert r.returncode == 2


def test_cli_skip_invalid(tmp_path):
    inp = tmp_path / "bad.jsonl"
    inp.write_text(
        '{"timestamp":"2008-11-05T04:30:00","level":"INFO","source":"app","message":"h"}\n'
        "not json\n",
        encoding="utf-8",
    )
    out = tmp_path / "r.json"
    r = _run(
        "analyze", str(inp), "--format", "jsonl", "--output", str(out), "--skip-invalid"
    )
    assert r.returncode == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["total_events"] == 1
    assert data["skipped_invalid"] == 1


def test_cli_unicode_and_multifile(tmp_path):
    f1 = tmp_path / "a.jsonl"
    f1.write_text(
        '{"timestamp":"2008-11-05T04:30:00","level":"INFO","source":"приложение","message":"привет"}\n',
        encoding="utf-8",
    )
    f2 = tmp_path / "b.jsonl"
    f2.write_text(
        '{"timestamp":"2008-11-06T04:30:00","level":"ERROR","source":"бд","message":"ошибка"}\n',
        encoding="utf-8",
    )
    out = tmp_path / "r.json"
    r = _run("analyze", str(f1), str(f2), "--format", "jsonl", "--output", str(out))
    assert r.returncode == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["total_events"] == 2
    assert data["by_source"]["приложение"] == 1


def test_cli_csv_report(tmp_path):
    inp = tmp_path / "in.csv"
    inp.write_text(
        "timestamp,level,source,message\n"
        "2008-11-05T04:30:00,INFO,app,hello\n",
        encoding="utf-8",
    )
    out = tmp_path / "report.csv"
    r = _run(
        "analyze",
        str(inp),
        "--format",
        "csv",
        "--output",
        str(out),
        "--report-format",
        "csv",
    )
    assert r.returncode == 0
    text = out.read_text(encoding="utf-8")
    assert "total_events" in text
    assert "by_level" in text