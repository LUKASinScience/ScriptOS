import json
from pathlib import Path

from scriptos.execution.executor import run_tool
from scriptos.execution.record import validate

FIX = Path("tests/fixtures").resolve()


def test_record_is_off_by_default(tmp_path):
    r = run_tool("analyze", ["python3", str(FIX / "analyze.py"), "--input", str(FIX / "samples.csv")], tmp_path)
    assert not list(r.run_dir.glob("*.runrecord.json"))


def test_record_valid_and_has_no_absolute_paths(tmp_path):
    csv = FIX / "samples.csv"
    r = run_tool("analyze", ["python3", str(FIX / "analyze.py"), "--input", str(csv)], tmp_path,
                 record_inputs=[str(csv)], extra_env={"SECRET_TOKEN": "hunter2"})
    text = next(r.run_dir.glob("*.runrecord.json")).read_text()
    rec = json.loads(text)
    assert validate(rec) == []
    assert rec["source"] == "scriptos" and rec["entities"][0]["sha256"]
    assert str(Path.home()) not in text and str(tmp_path) not in text and "hunter2" not in text


def test_validate_rejects_broken_record():
    assert validate({"schema_version": 2})
    assert validate([])


def test_cli_tool_run_record(tmp_path):
    import subprocess, sys
    data = tmp_path / "in.txt"
    data.write_text("hello")
    d = tmp_path / "echo.toml"
    d.write_text('[tool]\nname = "wc_tool"\nexecutable = "wc"\n\n[[flags]]\nflag = "-c"\ntype = "file_in"\nlabel = "File"\nrequired = true\n')
    r = subprocess.run([sys.executable, "-m", "scriptos.cli", "tool", "run", str(d), "--set", f"c={data}", "--record", "--yes"],
                       capture_output=True, text=True, cwd=tmp_path, env={**__import__("os").environ, "PYTHONPATH": str(Path.cwd())})
    assert r.returncode == 0, r.stderr
    rec = json.loads(next((tmp_path / "runs").glob("*/*.runrecord.json")).read_text())
    assert validate(rec) == [] and any(e["role"] == "input" and e["sha256"] for e in rec["entities"])
    assert str(tmp_path) not in json.dumps(rec)
