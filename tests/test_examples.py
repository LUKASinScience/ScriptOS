import subprocess
import sys

from scriptos.storage import examples


def test_examples_listed_and_runnable():
    found = examples.list_examples()
    assert {"hello_stats", "reliontree_tree"} <= set(found)
    out = subprocess.run([sys.executable, str(found["hello_stats"]), "--numbers", "1,2,3", "--verbose"],
                         capture_output=True, text=True)
    assert out.returncode == 0 and "mean=2.00" in out.stdout and "median=2.00" in out.stdout


def test_preset_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(examples, "_PRESETS_PATH", tmp_path / "presets.json")
    assert examples.list_presets("a.py") == {}
    examples.save_preset("a.py", "fast", {"x": "1"})
    examples.save_preset("b.py", "other", {"y": "2"})
    assert examples.list_presets("a.py") == {"fast": {"x": "1"}}
