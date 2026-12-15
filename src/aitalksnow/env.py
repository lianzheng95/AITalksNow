from __future__ import annotations

from pathlib import Path
import os


ROOT = Path(__file__).resolve().parents[2]


def load_env_file(path: str | Path | None = None) -> None:
    """Load a project-local dotenv file without overriding exported variables."""
    env_path = Path(path) if path is not None else ROOT / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if key.startswith("export "):
            key = key[len("export ") :].strip()
        if key:
            os.environ.setdefault(key, value.strip().strip("\"'"))
