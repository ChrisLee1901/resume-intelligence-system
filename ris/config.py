"""Settings from environment variables, then .env, then defaults."""
import os
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

DEFAULTS = {
    "RIS_MODEL": "gemini-3.5-flash-lite",
    "RIS_FALLBACK_MODEL": "gemini-3.1-flash-lite",
    "RIS_EMBED_MODEL": "gemini-embedding-2",
    "RIS_RPM": 12,
    "RIS_TPM": 200000,
    "RIS_EMBED_TPM": 25000,
    "RIS_MAX_CONTEXT_TOKENS": 60000,
}


def load(env_file: Path = ENV_FILE) -> dict:
    values = {}
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            key, sep, value = line.partition("=")
            if sep and not key.lstrip().startswith("#"):
                values[key.strip()] = value.strip().strip("\"'")
    cfg = {}
    for name, default in {"GEMINI_API_KEY": "", **DEFAULTS}.items():
        value = os.environ.get(name, "").strip().strip("\"'") or values.get(name) or default
        try:
            cfg[name] = type(default)(value)
        except ValueError:
            raise ValueError(f"{name} must be an integer") from None
        if isinstance(default, int) and cfg[name] <= 0:
            raise ValueError(f"{name} must be a positive integer")
    return cfg
