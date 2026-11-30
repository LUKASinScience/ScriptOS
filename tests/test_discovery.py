from pathlib import Path

from scriptos.core.tool import ParameterType
from scriptos.discovery.python_parser import parse_python_script

FIXTURE = Path(__file__).parent / "fixtures" / "sample_script.py"


def test_parses_all_parameters():
    tool = parse_python_script(str(FIXTURE))
    names = {p.name: p for p in tool.parameters}
    assert set(names) == {"input", "threshold", "threads", "verbose", "output_dir"}


def test_types_and_defaults():
    tool = parse_python_script(str(FIXTURE))
    by_name = {p.name: p for p in tool.parameters}
    assert by_name["input"].param_type == ParameterType.FILE_IN
    assert by_name["input"].required is True
    assert by_name["threshold"].param_type == ParameterType.FLOAT
    assert by_name["threshold"].default == 0.05
    assert by_name["threads"].param_type == ParameterType.INT
    assert by_name["threads"].default == 4
    assert by_name["verbose"].param_type == ParameterType.BOOL
    assert by_name["output_dir"].param_type == ParameterType.DIRECTORY


def test_reads_module_docstring_as_description():
    tool = parse_python_script(str(Path(__file__).parent / "fixtures" / "analyze.py"))
    assert "CSV" in tool.description


def test_detects_non_stdlib_dependencies():
    tool = parse_python_script(str(FIXTURE))
    assert [d.name for d in tool.dependencies] == ["numpy"]


if __name__ == "__main__":
    test_parses_all_parameters()
    test_types_and_defaults()
    test_reads_module_docstring_as_description()
    test_detects_non_stdlib_dependencies()
    print("ok")


def test_reliontree_wrapper_builds_a_clean_form():
    """The single-purpose reliontree wrapper (a showcase script) parses into one tidy form: dir in, file out, choice."""
    tool = parse_python_script(str(Path(__file__).parent / "fixtures" / "reliontree_tree.py"))
    by_name = {p.name: p for p in tool.parameters}
    assert list(by_name) == ["project_dir", "job", "format", "output_file"]
    assert by_name["project_dir"].param_type == ParameterType.DIRECTORY and by_name["project_dir"].required
    assert by_name["output_file"].param_type == ParameterType.FILE_OUT
    assert by_name["format"].choices == ["text", "svg", "html", "json"] and by_name["format"].default == "html"
    assert "reliontree" in [d.name for d in tool.dependencies]
