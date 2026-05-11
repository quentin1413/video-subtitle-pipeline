from __future__ import annotations

import os
from pathlib import Path


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def local_env_path() -> Path:
    return project_root() / ".env.local"


def load_local_env(override: bool = True) -> dict[str, str]:
    env_file = local_env_path()
    loaded: dict[str, str] = {}
    if not env_file.exists():
        return loaded

    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = strip_quotes(value.strip())
        loaded[key] = value
        if override or key not in os.environ or not os.environ.get(key):
            os.environ[key] = value
    return loaded


def save_local_env(values: dict[str, str]) -> Path:
    env_file = local_env_path()
    lines = [
        "# Project-local runtime secrets and overrides",
    ]
    for key in sorted(values):
        lines.append(f"{key}={values[key]}")
    env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return env_file


def strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value
