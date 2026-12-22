from datetime import datetime
from pathlib import Path


def create_run_directory(base: Path, tool_name: str) -> Path:
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    base.mkdir(parents=True, exist_ok=True)
    run_dir, n = base / f"{stamp}_{tool_name}", 1
    while True:
        try:
            run_dir.mkdir()  # never reuse a folder: a second run in the same second would overwrite the first
            return run_dir
        except FileExistsError:
            n += 1
            run_dir = base / f"{stamp}_{tool_name}_{n}"
