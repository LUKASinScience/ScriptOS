import os
import subprocess
import sys
import threading
from pathlib import Path

from scriptos.discovery.python_parser import parse_python_script
from scriptos.execution import record
from scriptos.execution.command_builder import build_command
from scriptos.execution.executor import run_tool
from scriptos.execution.run_directory import create_run_directory


def test_two_runs_in_the_same_second_get_their_own_folder(tmp_path):
    assert len({create_run_directory(tmp_path, "t") for _ in range(3)}) == 3


def test_label_has_no_user_name_when_cwd_is_above_home():
    f = str(Path.home() / "data" / "x.txt")
    assert record._label(f, Path(Path.home().anchor)) == "x.txt"
    assert Path(record._label(f, Path.home())) == Path("data/x.txt")


def test_undecodable_output_does_not_hang_the_run(tmp_path):
    code = 'import sys; sys.stdout.buffer.write(bytes([0x81, 10]) + b"line\\n" * 100000)'
    done = []
    t = threading.Thread(target=lambda: done.append(run_tool("t", [sys.executable, "-c", code], tmp_path)), daemon=True)
    t.start()
    t.join(30)
    assert done and (done[0].run_dir / "stdout.log").read_text(encoding="utf-8", errors="replace").count("line") == 100000


def test_store_false_box_starts_unchecked(tmp_path):
    s = tmp_path / "s.py"
    s.write_text("import argparse\np = argparse.ArgumentParser()\n"
                 "p.add_argument('--no-x', action='store_false', default=True)\n")
    assert "--no-x" not in build_command(parse_python_script(str(s)), {})


def test_every_app_build_ships_definitions_and_examples():
    assert '("tooldefs", "examples")' in Path("packaging/ScriptOS.spec").read_text()
    for f in ("build_windows.bat", ".github/workflows/release.yml"):
        for d in ("tooldefs", "examples"):
            assert f"scriptos/{d}:scriptos/{d}" in Path(f).read_text(), (f, d)


def test_gui_survives_broken_script_and_busy_workflow(tmp_path, monkeypatch):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication, QListWidgetItem, QMessageBox, QWidget
    from scriptos.gui.pages import workflows_page, workspace_page
    from scriptos.storage.examples import list_examples

    app = QApplication.instance() or QApplication([])
    window = QWidget()
    for name in ("refresh_recent_menu", "leave_workflows", "go_to_empty_state", "go_to_environments"):
        setattr(window, name, lambda: None)
    warned = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: warned.append(a))
    bad = tmp_path / "bad.py"
    bad.write_text("def (:\n")
    page = workspace_page.WorkspacePage(window)
    assert page.load_path(str(bad)) is False and warned and page.tool is None

    monkeypatch.setattr(workspace_page, "add_recent", lambda *a: None)
    page.load_path(str(list_examples()["hello_stats"]))
    assert page._current_runs_base() == Path.home() / "ScriptOS_runs"  # never inside the app bundle

    flows = workflows_page.WorkflowsPage(window)
    monkeypatch.setattr(workflows_page.workflow_storage, "get_steps", lambda n: ["a.py"])
    flows._workflow_runner = type("R", (), {"isRunning": lambda self: True})()
    flows._render_workflow_detail(QListWidgetItem("w"))
    assert not flows.run_workflow_btn.isEnabled()


def test_cli_missing_program_is_a_message_not_a_traceback(tmp_path):
    r = subprocess.run([sys.executable, "-m", "scriptos.cli", "tool", "from-help", "no-such-program", "--yes"],
                       capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str(Path.cwd())})
    assert r.returncode == 1 and r.stderr.startswith("scriptos:")
    assert "Traceback" not in r.stderr
