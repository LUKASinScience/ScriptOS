"""Built-in example scripts (shipped in scriptos/examples) and named form presets (JSON in ~/.scriptos)."""
import json
from pathlib import Path

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"
_PRESETS_PATH = Path.home() / ".scriptos" / "presets.json"


def list_examples() -> dict[str, Path]:
    return {p.stem: p for p in sorted(EXAMPLES_DIR.glob("*.py")) if p.stem != "__init__"}


def _load_all() -> dict:
    try:
        return json.loads(_PRESETS_PATH.read_text())
    except (OSError, json.JSONDecodeError):
        return {}


def list_presets(script_path: str) -> dict[str, dict]:
    return _load_all().get(str(script_path), {})


def save_preset(script_path: str, name: str, values: dict):
    data = _load_all()
    data.setdefault(str(script_path), {})[name] = values
    _PRESETS_PATH.parent.mkdir(parents=True, exist_ok=True)
    _PRESETS_PATH.write_text(json.dumps(data, indent=2))
