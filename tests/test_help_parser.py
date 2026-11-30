import json
import subprocess
import sys
from pathlib import Path

from scriptos.core.tool import ParameterType
from scriptos.discovery.help_parser import parse_help_text

HELP = Path(__file__).parent / "fixtures" / "help"
_VENV_TRUTH = {"--system-site-packages": "bool", "--symlinks": "bool", "--copies": "bool", "--clear": "bool",
               "--upgrade": "bool", "--without-pip": "bool", "--prompt": "value", "--upgrade-deps": "bool"}
if sys.version_info >= (3, 13):
    _VENV_TRUTH["--without-scm-ignore-files"] = "bool"


def measure(text: str, truth: dict):
    """(flags found, flags expected, flags found with the right bool/value kind, invented flags)"""
    found = {p.flag: "bool" if p.param_type == ParameterType.BOOL else "value" for p in parse_help_text(text, "x").parameters}
    hit = [f for f in truth if f in found]
    kind_ok = [f for f in hit if found[f] == truth[f]]
    extra = [f for f in found if f not in truth and f not in ("-h", "--help")]
    return len(hit), len(truth), len(kind_ok), extra


def _fixture(name):
    return (HELP / f"{name}.txt").read_text(), json.loads((HELP / f"{name}.truth.json").read_text())


def test_hit_rate_on_mocked_help_texts():
    # floors, not targets: the measured numbers are in the docs; a drop means a regression
    for name, floor in [("relion_postprocess", 1.0), ("relion_mask_create", 1.0), ("samtools_view", 0.9), ("gmx_grompp", 0.5)]:
        hit, total, kind_ok, extra = measure(*_fixture(name))
        assert hit / total >= floor, (name, hit, total)
        assert kind_ok >= hit * 0.9, (name, kind_ok, hit)
        assert not extra, (name, extra)


def test_hit_rate_on_real_help_of_installed_program():
    out = subprocess.run([sys.executable, "-m", "venv", "--help"], capture_output=True, text=True).stdout
    hit, total, kind_ok, extra = measure(out, _VENV_TRUTH)
    assert hit == total and kind_ok == total and not extra


def test_types_from_help():
    tool = parse_help_text(*_fixture("gmx_grompp")[:1], "gmx_grompp")
    by_flag = {p.flag: p for p in tool.parameters}
    assert by_flag["-o"].param_type == ParameterType.FILE_OUT
    assert by_flag["-f"].param_type == ParameterType.FILE_IN
    assert by_flag["-maxwarn"].param_type == ParameterType.INT
    assert by_flag["-time"].param_type == ParameterType.FLOAT
    assert "Topology file" in by_flag["-p"].description
    assert tool.needs_confirmation
