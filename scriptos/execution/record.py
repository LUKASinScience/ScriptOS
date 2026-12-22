"""Writes a labprov-compatible run record (schema_version 1, same shape as LaBook's backend/labprov).
Paths are relative labels only: no absolute paths, no user names, no environment values."""
import datetime
import hashlib
import json
import re
from pathlib import Path

SCHEMA_VERSION = 1
MAX_HASH_BYTES = 1 << 30  # shortcut: files over 1 GB get sha256 null, make it an option if people ask


def redact(command: list[str], secrets) -> list[str]:
    """Blank out wallet values. Short values only as a whole argument or after "=", else they would mangle the command."""
    out = []
    for arg in command:
        for s in sorted(filter(None, secrets), key=len, reverse=True):
            if arg == s:
                arg = "***"
            elif len(s) >= 4:
                arg = arg.replace(s, "***")
            elif arg.endswith("=" + s):
                arg = arg[:-len(s)] + "***"
        out.append(arg)
    return out


def _label(arg: str, cwd: Path) -> str:
    if arg.startswith("-") and "=" in arg:  # --out=/abs/path: label only the value
        k, v = arg.split("=", 1)
        return f"{k}={_label(v, cwd)}"
    p = Path(arg)
    if not p.is_absolute():
        return arg
    if cwd in Path.home().parents:  # e.g. "/" for a Finder-launched app: relative would contain the user name
        return p.name
    try:
        return str(p.relative_to(cwd))
    except ValueError:
        return p.name


def _entity(path: Path, label: str, role: str) -> dict:
    ok = path.is_file()
    size = path.stat().st_size if ok else None
    h = None
    if ok and size <= MAX_HASH_BYTES:
        d = hashlib.sha256()
        try:
            with open(path, "rb") as f:
                for ch in iter(lambda: f.read(1 << 20), b""):
                    d.update(ch)
            h = d.hexdigest()
        except OSError:  # unreadable input must not turn a finished run into a crash
            pass
    return {"id": f"file:{role}:{label}", "path": label, "size": size, "sha256": h, "role": role}


def snapshot_inputs(inputs: list[str], cwd: Path | None = None) -> list[dict]:
    """Hash inputs BEFORE the run (a script may overwrite them). Duplicates dropped, name clashes get ~N."""
    cwd = cwd or Path.cwd()
    ents, seen, labels = [], set(), set()
    for i in inputs:
        if i in seen:
            continue
        seen.add(i)
        lab, n = _label(i, cwd), 1
        while lab in labels:
            n += 1
            lab = f"{_label(i, cwd)}~{n}"
        labels.add(lab)
        ents.append(_entity(Path(i), lab, "input"))
    return ents


def build_record(tool_name: str, command: list[str], run_dir: Path, exit_code: int,
                 duration: float, ents: list[dict], cwd: Path | None = None) -> dict:
    cwd = cwd or Path.cwd()
    now = datetime.datetime.now(datetime.timezone.utc)
    sw_id = f"sw:{Path(command[0]).name}@unknown"  # shortcut: interpreter version not read, running command[0] is unsafe for tool definitions
    outs = [_entity(f, f.name, "output") for f in sorted(run_dir.iterdir())
            if f.is_file() and not f.name.endswith(".runrecord.json")]
    act = {"id": f"run:{run_dir.name}", "type": "ScriptRun", "type_label": tool_name,
           "status": "success" if exit_code == 0 else "failed", "software": sw_id,
           "params": {"command": [_label(a, cwd) for a in command], "exit_code": exit_code,
                      "duration_seconds": round(duration, 2)},
           "ended": now.strftime("%Y-%m-%dT%H:%M:%SZ")}
    return {"schema_version": SCHEMA_VERSION, "kind": "labprov-record", "source": "scriptos",
            "created": act["ended"], "software": [{"id": sw_id, "name": Path(command[0]).name, "version": None}],
            "entities": ents + outs, "activities": [act],
            "links": [{"activity": act["id"], "used": [e["id"] for e in ents],
                       "generated": [e["id"] for e in outs]}]}


def input_files(tool, values: dict) -> list[str]:
    """Values of file-input fields that name an existing file."""
    from scriptos.core.tool import ParameterType
    return [values[p.name] for p in tool.parameters
            if p.param_type == ParameterType.FILE_IN and values.get(p.name) and Path(values[p.name]).is_file()]


def write_record(run_dir: Path, *args, **kw) -> Path:
    rec = build_record(*args, run_dir=run_dir, **kw)
    out = run_dir / f"{run_dir.name}.runrecord.json"
    out.write_text(json.dumps(rec, indent=2))
    return out


def validate(rec):
    """Copy of LaBook backend/labprov/core.py validate. shortcut: keep both in sync via examples/scriptos-run.json."""
    err = []
    if not isinstance(rec, dict):
        return ["record is not an object"]
    if rec.get("schema_version") != SCHEMA_VERSION:
        err.append("schema_version must be %d, got %r" % (SCHEMA_VERSION, rec.get("schema_version")))
    bad = [k for k in ("software", "entities", "activities", "links") if not isinstance(rec.get(k), list)]
    if bad:
        return err + ["%s must be a list" % k for k in bad]
    for k in ("software", "entities", "activities", "links"):
        if not all(isinstance(x, dict) for x in rec[k]):
            return err + ["%s items must be objects" % k]
    ids = {}
    for kind in ("software", "entities", "activities"):
        for x in rec[kind]:
            i = x.get("id")
            if not isinstance(i, str) or not i:  # also keeps unhashable ids (list/dict) from crashing the lookups below
                err.append("%s item without id" % kind)
                continue
            if i in ids:
                err.append("duplicate id %s" % i)
            else:
                ids[i] = kind
    for e in rec["entities"]:
        h = e.get("sha256")
        if h is not None and not re.fullmatch(r"[0-9a-f]{64}", str(h)):
            err.append("%s: bad sha256" % e.get("id"))
        if not e.get("path"):
            err.append("%s: missing path" % e.get("id"))
    for a in rec["activities"]:
        if not isinstance(a.get("software"), str):
            a = {**a, "software": None}
        if not a.get("type"):
            err.append("%s: missing type" % a.get("id"))
        if ids.get(a.get("software")) != "software":
            err.append("%s: unknown software %r" % (a.get("id"), a.get("software")))
        if not isinstance(a.get("params", {}), dict):
            err.append("%s: params must be an object" % a.get("id"))
    for l in rec["links"]:
        if not isinstance(l.get("activity"), str) or ids.get(l["activity"]) != "activities":
            err.append("link to unknown activity %r" % l.get("activity"))
        if not isinstance(l.get("used", []), list) or not isinstance(l.get("generated", []), list):
            err.append("link %s: used/generated must be lists" % l.get("activity"))
            continue
        for e in l.get("used", []) + l.get("generated", []):
            if not isinstance(e, str) or ids.get(e) != "entities":
                err.append("link %s refers to unknown entity %r" % (l.get("activity"), e))
    return err
