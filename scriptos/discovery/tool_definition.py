"""Tool definitions: a TOML file describing the flags of a program that has no argparse
(relion_*, samtools, gmx, ...), loaded into the same Tool/Parameter model the form uses.

    [tool]
    name = "relion_postprocess"      # shown in the UI
    executable = "relion_postprocess"  # looked up on PATH, or an absolute path
    description = "..."
    docs_url = "..."

    [[flags]]
    flag = "--angpix"                # required
    type = "float"                   # a ParameterType value, default "str"
    help = "Pixel size in Angstroms"
    required = false
    default = -1
    choices = []                     # also: label, min, max, extensions

TOML (stdlib tomllib) rather than YAML: no extra dependency.
"""
import tomllib
from pathlib import Path

from scriptos.core.tool import Parameter, ParameterType, Tool

SHIPPED_DIR = Path(__file__).resolve().parent.parent / "tooldefs"


def shipped_definitions() -> dict[str, Path]:
    return {p.stem: p for p in sorted(SHIPPED_DIR.glob("*.toml"))}


def load_tool_definition(path: str | Path) -> Tool:
    path = Path(path)
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    meta = data.get("tool", {})
    for key in ("name", "executable"):
        if not meta.get(key):
            raise ValueError(f"{path.name}: [tool] needs '{key}'")

    params = []
    for entry in data.get("flags", []):
        flag = entry.get("flag", "")
        if not flag.startswith("-"):
            raise ValueError(f"{path.name}: every [[flags]] entry needs a 'flag' starting with '-' (got {flag!r})")
        try:
            ptype = ParameterType(entry.get("type", "str"))
        except ValueError:
            raise ValueError(f"{path.name}: {flag}: unknown type {entry['type']!r}") from None
        name = flag.lstrip("-").replace("-", "_")
        params.append(Parameter(
            name=name,
            flag=flag,
            param_type=ptype,
            label=entry.get("label") or name.replace("_", " ").title(),
            description=entry.get("help", ""),
            required=entry.get("required", False),
            default=entry.get("default"),
            min_value=entry.get("min"),
            max_value=entry.get("max"),
            choices=entry.get("choices", []),
            extensions=entry.get("extensions", []),
        ))
    return Tool(
        name=meta["name"],
        script_path=str(path),
        interpreter="custom",
        parameters=params,
        description=meta.get("description", ""),
        docs_url=meta.get("docs_url"),
        citation=meta.get("citation"),
        source="tool_definition",
        executable=meta["executable"],
        needs_confirmation=SHIPPED_DIR not in path.resolve().parents,
    )


def resolve_definition(name_or_path: str) -> Path | None:
    """A path to a .toml file, or the name of a shipped definition."""
    if Path(name_or_path).is_file():
        return Path(name_or_path)
    return shipped_definitions().get(name_or_path)
