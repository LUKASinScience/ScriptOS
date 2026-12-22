import json
import sys
from pathlib import Path

import pytest
from cryptography.fernet import Fernet

from scriptos.environments import credentials
from scriptos.workflows.runner import run_workflow
from scriptos.execution.executor import run_tool
from scriptos.execution.record import validate

FIX = Path("tests/fixtures").resolve()
NOOP = [sys.executable, "-c", "pass"]  # no true/echo/sh/wc: CI also runs on Windows
ECHO = [sys.executable, "-c", "import sys; print(*sys.argv[1:])"]


def test_record_is_off_by_default(tmp_path):
    r = run_tool("analyze", [sys.executable, str(FIX / "analyze.py"), "--input", str(FIX / "samples.csv")], tmp_path)
    assert not list(r.run_dir.glob("*.runrecord.json"))


def test_record_valid_and_has_no_absolute_paths(tmp_path):
    csv = FIX / "samples.csv"
    r = run_tool("analyze", [sys.executable, str(FIX / "analyze.py"), "--input", str(csv)], tmp_path,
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
    data.write_text("pass")  # runs as: python -B in.txt
    d = tmp_path / "echo.toml"
    d.write_text(f'[tool]\nname = "wc_tool"\nexecutable = {json.dumps(sys.executable)}\n\n[[flags]]\nflag = "-B"\ntype = "file_in"\nlabel = "File"\nrequired = true\n')
    r = subprocess.run([sys.executable, "-m", "scriptos.cli", "tool", "run", str(d), "--set", f"B={data}", "--record", "--yes"],
                       capture_output=True, text=True, cwd=tmp_path, env={**__import__("os").environ, "PYTHONPATH": str(Path.cwd())})
    assert r.returncode == 0, r.stderr
    rec = json.loads(next((tmp_path / "runs").glob("*/*.runrecord.json")).read_text())
    assert validate(rec) == [] and any(e["role"] == "input" and e["sha256"] for e in rec["entities"])
    assert str(tmp_path) not in json.dumps(rec)


def _rec(tmp_path, command, inputs):
    r = run_tool("t", command, tmp_path / "runs", record_inputs=inputs)
    return json.loads(next(r.run_dir.glob("*.runrecord.json")).read_text())


def test_duplicate_and_same_name_inputs_stay_valid(tmp_path):
    (tmp_path / "d").mkdir()
    a, b = tmp_path / "a.txt", tmp_path / "d" / "a.txt"
    a.write_text("1"); b.write_text("2")
    assert validate(_rec(tmp_path, NOOP, [str(a), str(a), str(b)])) == []


def test_input_hashed_before_run_and_unreadable_ok(tmp_path):
    import hashlib
    f = tmp_path / "m.txt"
    f.write_text("before")
    rec = _rec(tmp_path, [sys.executable, "-c", "import pathlib, sys; pathlib.Path(sys.argv[1]).write_text('after')", str(f)], [str(f)])
    assert rec["entities"][0]["sha256"] == hashlib.sha256(b"before").hexdigest()
    if sys.platform == "win32":
        return  # chmod(0) does not make a file unreadable there
    g = tmp_path / "g.txt"
    g.write_text("x"); g.chmod(0)
    try:
        assert _rec(tmp_path, NOOP, [str(g)])["entities"][0]["sha256"] is None
    finally:
        g.chmod(0o600)


def test_flag_equals_abs_path_is_labelled(tmp_path):
    rec = _rec(tmp_path, [*NOOP, f"--out={tmp_path / 'secret' / 'f.txt'}"], [])
    assert rec["activities"][0]["params"]["command"][-1] == "--out=f.txt"


def test_no_record_when_program_cannot_start(tmp_path):
    r = run_tool("t", ["/nonexistent/zz"], tmp_path, record_inputs=[])
    assert r.exit_code == -1 and not list(r.run_dir.glob("*.runrecord.json"))


def test_gui_checkbox_passes_record_inputs(monkeypatch, tmp_path):
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication, QWidget
    from scriptos.discovery.tool_definition import load_tool_definition
    from scriptos.gui.pages import workspace_page as wp

    class Win(QWidget):
        def __getattr__(self, n):
            return lambda *a, **k: None

    app = QApplication.instance() or QApplication([])
    page = wp.WorkspacePage(Win())
    d = tmp_path / "t.toml"
    d.write_text('[tool]\nname = "wc_tool"\nexecutable = "wc"\n\n[[flags]]\nflag = "-c"\ntype = "file_in"\nlabel = "F"\nrequired = true\n')
    f = tmp_path / "in.txt"
    f.write_text("hi")
    page.tool = load_tool_definition(d)
    page._confirmed_executables.add("wc")  # skip the modal confirmation dialog
    monkeypatch.setattr(page, "_values", lambda: {"c": str(f)})
    monkeypatch.setattr(page, "_current_runs_base", lambda: tmp_path / "runs")
    got = []

    class W:
        def __init__(self, *a):
            got.append(a[-1])
            self.line_received = self.finished_run = type("S", (), {"connect": lambda s, f: None})()
        def start(self): pass

    monkeypatch.setattr(wp, "RunWorker", W)
    page.run_tool()
    page.record_check.setChecked(True)
    page.run_tool()
    assert got == [None, [str(f)]]


def test_validate_gives_errors_not_crashes_on_wrong_types():
    base = {"schema_version": 1, "software": [], "entities": [], "activities": [], "links": []}
    for bad in ({"entities": [1]}, {"software": [{"id": ["x"]}]}, {"links": [{}]}, {"links": [{"activity": "a", "used": "s"}]}):
        assert validate({**base, **bad})


def test_cli_run_record(tmp_path):
    import os, subprocess, sys
    (tmp_path / "s.py").write_text("import argparse\np=argparse.ArgumentParser()\np.add_argument('--input')\np.add_argument('--output-file')\np.parse_args()\n")
    (tmp_path / "in.txt").write_text("a")
    (tmp_path / "old.txt").write_text("b")
    r = subprocess.run([sys.executable, "-m", "scriptos.cli", "run", "--record", "s.py", "--input=in.txt", "--output-file", "old.txt"],
                       capture_output=True, text=True, cwd=tmp_path, env={**os.environ, "PYTHONPATH": str(Path.cwd())})
    assert r.returncode == 0, r.stderr
    rec = json.loads(next((tmp_path / "runs").glob("*/*.runrecord.json")).read_text())
    assert validate(rec) == [] and [e["path"] for e in rec["entities"] if e["role"] == "input"] == ["in.txt"]


@pytest.mark.parametrize("record", [False, True])
def test_workflow_record_is_opt_in(tmp_path, record):
    (tmp_path / "s.py").write_text("print(1)\n")
    assert run_workflow([str(tmp_path / "s.py")], record=record)
    assert len(list((tmp_path / "runs").glob("*/*.runrecord.json"))) == record


def test_wallet_values_are_redacted(tmp_path):
    cmd = [*ECHO, "s3cret-value", "--token=s3cret-value", "/x/s3cret-value", "--pin=12", "v12"]
    r = run_tool("t", cmd, tmp_path, record_inputs=[], extra_env={"A": "s3cret-value", "B": "12", "C": ""})
    text = next(r.run_dir.glob("*.runrecord.json")).read_text() + (r.run_dir / "command.json").read_text()
    assert "s3cret" not in text and "--pin=12" not in text and "--pin=***" in text and "v12" in text
    assert "s3cret-value" in (r.run_dir / "stdout.log").read_text()  # the program still got the real value


@pytest.mark.parametrize("key", [None, b"garbage", Fernet.generate_key()])
def test_lost_or_wrong_wallet_key_is_an_error(monkeypatch, tmp_path, key):
    monkeypatch.setattr(credentials, "_DIR", tmp_path)
    monkeypatch.setattr(credentials, "_KEY_PATH", tmp_path / "secret.key")
    monkeypatch.setattr(credentials, "_STORE_PATH", tmp_path / "store.json")
    credentials.set_secret("s", "TOKEN", "hunter2")
    assert credentials.resolve_env("s") == {"TOKEN": "hunter2"}
    store = (tmp_path / "store.json").read_text()
    (tmp_path / "secret.key").unlink()
    if key:
        (tmp_path / "secret.key").write_bytes(key)
    with pytest.raises(credentials.WalletError, match="TOKEN"):
        credentials.resolve_env("s")
    assert (tmp_path / "store.json").read_text() == store and (tmp_path / "secret.key").exists() == bool(key)


def test_damaged_wallet_file_is_kept_not_overwritten(tmp_path, monkeypatch):
    from scriptos.environments import credentials as c
    monkeypatch.setattr(c, "_DIR", tmp_path)
    monkeypatch.setattr(c, "_KEY_PATH", tmp_path / "secret.key")
    monkeypatch.setattr(c, "_STORE_PATH", tmp_path / "credentials.enc.json")
    (tmp_path / "credentials.enc.json").write_text("{broken")
    c.set_secret("s", "K", "v")
    assert [p.read_text() for p in tmp_path.glob("*.corrupt-*")] == ["{broken"]
    assert c.resolve_env("s") == {"K": "v"}
