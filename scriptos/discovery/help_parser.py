"""Heuristic reader for `--help` text of programs without argparse (GNU/argparse style,
RELION style `--flag (default) : text`, samtools/gmx style). Output is a draft Tool
the user should review: `--help` is not standardised, so some flags are missed and
types are guesses (see the hit rates in the docs).
ponytail: one regex per line, no multi-line flag signatures; upgrade path is a
per-program definition file (tool_definition.py), which always wins.
"""
import re

from scriptos.core.tool import Parameter, ParameterType, Tool
from scriptos.discovery.file_heuristics import guess_file_type

_FLAGS = r"-{1,2}[A-Za-z0-9@][\w-]*"
_LINE = re.compile(
    rf"^\s+(?P<flags>{_FLAGS}(?:\s*[,|]\s*{_FLAGS})*)"  # -o, --out
    r"(?P<rest>(?:[ =].*)?)$"
)
_METAVAR = re.compile(r"^\s*=?(?P<m>\[?<[^>]+>\]?|\[?[A-Z][A-Z0-9_|:.-]+\]?|\{[^}]+\})(?=\s|$)")
_DEFAULT = re.compile(r"^\s*\((?P<d>[^)]*)\)")
_GMX_ATTR = re.compile(r"\((?P<a>(?:Input|Output|In/Out|Opt\.)(?:, ?Opt\.)?)\)")
_NUM = {"INT": ParameterType.INT, "FLOAT": ParameterType.FLOAT, "NUM": ParameterType.FLOAT, "NUMBER": ParameterType.FLOAT, "REAL": ParameterType.FLOAT}


def _number_type(text: str) -> ParameterType | None:
    try:
        int(text)
        return ParameterType.INT
    except ValueError:
        try:
            float(text)
            return ParameterType.FLOAT
        except ValueError:
            return None


def _parse_line(line: str) -> Parameter | None:
    m = _LINE.match(line.rstrip())
    if not m:
        return None
    flags = re.findall(_FLAGS, m["flags"])
    flag = next((f for f in flags if f.startswith("--")), flags[0])
    name = flag.lstrip("-").replace("-", "_")
    rest = m["rest"]

    metavar = _METAVAR.match(rest)
    if metavar:
        rest = rest[metavar.end():]
    default = _DEFAULT.match(rest)
    if default:
        rest = rest[default.end():]
    attr = _GMX_ATTR.search(rest)
    desc = rest.split(":", 1)[1] if rest.lstrip().startswith(":") else rest
    desc = _GMX_ATTR.sub("", desc).strip()

    choices: list[str] = []
    has_value = bool(metavar or default)
    meta = metavar["m"] if metavar else ""
    if meta.startswith("{"):
        choices = [c.strip() for c in meta.strip("{}").split(",")]
    dflt = default["d"].strip() if default else ""
    if dflt in ("", "<unset>", "unset"):
        dflt = ""

    if not has_value:
        ptype = ParameterType.BOOL
    elif choices:
        ptype = ParameterType.CHOICE
    elif meta.strip("[]<>").upper() in _NUM:
        ptype = _NUM[meta.strip("[]<>").upper()]
    elif meta in ("FILE", "PATH"):
        ptype = ParameterType.FILE_OUT if desc.lower().startswith(("output", "write")) else ParameterType.FILE_IN
    elif attr and "Output" in attr["a"]:
        ptype = ParameterType.FILE_OUT
    elif attr or meta.startswith("[<.") or "/" in meta:
        ptype = ParameterType.FILE_IN
    else:
        ptype = (_number_type(dflt) if dflt else None) or guess_file_type(name, desc) or ParameterType.STR
    if dflt:
        desc += f" (default {dflt})"  # the program applies its own defaults; don't pass them on

    return Parameter(
        name=name, flag=flag, param_type=ptype,
        label=name.replace("_", " ").title(), description=desc,
        choices=choices,
    )


def parse_help_text(text: str, name: str, executable: str | None = None) -> Tool:
    params: list[Parameter] = []
    indent = 0
    for line in text.splitlines():
        param = _parse_line(line)
        stripped = line.lstrip()
        if param:
            params.append(param)
            indent = len(line) - len(stripped)
        elif params and stripped and len(line) - len(stripped) > indent and not stripped.startswith("-"):
            params[-1].description = f"{params[-1].description} {stripped}".strip()  # wrapped help
        else:
            indent = 99  # prose after the option list is not a continuation
    return Tool(
        name=name, script_path="", interpreter="custom", parameters=params,
        source="tool_definition", executable=executable or name, needs_confirmation=True,
    )
