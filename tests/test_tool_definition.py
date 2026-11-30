import subprocess
from pathlib import Path
import sys

import pytest

from scriptos.core.tool import ParameterType
from scriptos.discovery.tool_definition import SHIPPED_DIR, load_tool_definition, shipped_definitions
from scriptos.execution.command_builder import build_command
from scriptos.validation.validators import is_runnable, validate_all

_DEFINITION = """
[tool]
name = "echo test"
executable = "{exe}"

[[flags]]
flag = "-c"
type = "str"
required = true

[[flags]]
flag = "--mode"
type = "choice"
choices = ["a", "b"]

[[flags]]
flag = "--loud"
type = "bool"
"""


@pytest.fixture
def definition(tmp_path):
    d = tmp_path / "dir with spaces"
    d.mkdir()
    path = d / "tool.toml"
    path.write_text(_DEFINITION.format(exe=Path(sys.executable).as_posix()))  # TOML strings treat "\" as an escape
    return path


def test_shipped_definitions_load_and_are_trusted():
    names = shipped_definitions()
    assert {"relion_postprocess", "relion_mask_create", "relion_image_handler", "relion_reconstruct", "relion_star_handler"} <= set(names)
    for path in names.values():
        tool = load_tool_definition(path)
        assert tool.executable == tool.name and tool.parameters and not tool.needs_confirmation
        assert len({p.flag for p in tool.parameters}) == len(tool.parameters)


def test_postprocess_types_and_command():
    tool = load_tool_definition(SHIPPED_DIR / "relion_postprocess.toml")
    by_flag = {p.flag: p for p in tool.parameters}
    assert by_flag["--i"].param_type == ParameterType.FILE_IN and by_flag["--i"].required
    assert by_flag["--auto_mask"].param_type == ParameterType.BOOL
    cmd = build_command(tool, {"i": "/data/my maps/half1.mrc", "auto_mask": "true", "angpix": "1.06", "half_maps": ""})
    assert cmd == ["relion_postprocess", "--i", "/data/my maps/half1.mrc", "--angpix", "1.06", "--auto_mask"]


def test_user_definition_needs_confirmation_and_validates(definition):
    tool = load_tool_definition(definition)
    assert tool.needs_confirmation
    assert not is_runnable(validate_all(tool.parameters, {}))  # -c is required
    assert not is_runnable(validate_all(tool.parameters, {"c": "x", "mode": "z"}))  # not a choice
    assert is_runnable(validate_all(tool.parameters, {"c": "x", "mode": "a"}))


def test_bad_definition_is_rejected(tmp_path):
    bad = tmp_path / "bad.toml"
    bad.write_text('[tool]\nname = "x"\n')
    with pytest.raises(ValueError, match="executable"):
        load_tool_definition(bad)


def _cli(*args, **kw):
    return subprocess.run([sys.executable, "-m", "scriptos.cli", "tool", *args], capture_output=True, text=True, stdin=subprocess.DEVNULL, **kw)


def test_cli_refuses_unconfirmed_definition_and_runs_with_yes(definition):
    refused = _cli("run", str(definition), "--set", "c=print(1)")
    assert refused.returncode == 1 and "confirmation" in refused.stderr
    ok = _cli("run", str(definition), "--set", "c=print('a b; echo hacked')", "--yes")  # no shell: stays one argument
    assert ok.returncode == 0 and ok.stdout.splitlines()[-1] == "a b; echo hacked"


def test_cli_list_and_dry_run():
    assert "relion_postprocess" in _cli("list").stdout
    out = _cli("run", "relion_mask_create", "--set", "ini_threshold=0.02", "--dry-run")
    assert out.returncode == 0 and out.stdout.strip() == "relion_mask_create --ini_threshold 0.02"
    assert _cli("run", "relion_mask_create", "--set", "nope=1", "--dry-run").returncode == 1
