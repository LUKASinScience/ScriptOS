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


def _rec(tmp_path, command, inputs):
    r = run_tool("t", command, tmp_path / "runs", record_inputs=inputs)
    return json.loads(next(r.run_dir.glob("*.runrecord.json")).read_text())


def test_duplicate_and_same_name_inputs_stay_valid(tmp_path):
    (tmp_path / "d").mkdir()
    a, b = tmp_path / "a.txt", tmp_path / "d" / "a.txt"
    a.write_text("1"); b.write_text("2")
    assert validate(_rec(tmp_path, ["true"], [str(a), str(a), str(b)])) == []


def test_input_hashed_before_run_and_unreadable_ok(tmp_path):
    import hashlib
    f = tmp_path / "m.txt"
    f.write_text("before")
    rec = _rec(tmp_path, ["sh", "-c", f"echo after > {f}"], [str(f)])
    assert rec["entities"][0]["sha256"] == hashlib.sha256(b"before").hexdigest()
    g = tmp_path / "g.txt"
    g.write_text("x"); g.chmod(0)
    try:
        assert _rec(tmp_path, ["true"], [str(g)])["entities"][0]["sha256"] is None
    finally:
        g.chmod(0o600)


def test_flag_equals_abs_path_is_labelled(tmp_path):
    rec = _rec(tmp_path, ["echo", "--out=/Users/x/secret/f.txt"], [])
    assert rec["activities"][0]["params"]["command"] == ["echo", "--out=f.txt"]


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
