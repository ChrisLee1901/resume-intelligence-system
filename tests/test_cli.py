import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from ris import config

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def cli(tmp_path):
    """Run a copy of the CLI, so the real .env and environment are never seen."""
    shutil.copy(ROOT / "run.py", tmp_path)
    shutil.copytree(ROOT / "ris", tmp_path / "ris")
    env = {k: v for k, v in os.environ.items() if k != "GEMINI_API_KEY" and not k.startswith("RIS_")}

    def run(*args, **extra):
        return subprocess.run([sys.executable, "run.py", *args], cwd=tmp_path, env=env | extra,
                              capture_output=True, encoding="utf-8")
    return run


def one_line_error(result):
    assert result.returncode != 0
    assert "Traceback" not in result.stderr
    assert len(result.stderr.strip().splitlines()) == 1
    return result.stderr


def test_extract_without_input_exits_2(cli):
    assert cli("extract", "--output", "out").returncode == 2


@pytest.mark.parametrize("args", [
    ("extract", "--input", "nope", "--output", "out"),
    ("index", "--input", "nope"),
    ("ask", "--questions", "nope", "--output", "out.jsonl"),
    ("eval", "--labels", "nope", "--output", "m.json"),
])
def test_missing_input(cli, args):
    assert "nope" in one_line_error(cli(*args))


def test_missing_key_names_variable_and_env_file(cli):
    err = one_line_error(cli("extract", "--input", ".", "--output", "out"))
    assert "GEMINI_API_KEY" in err and ".env.example" in err


def test_key_is_never_printed(cli):
    result = cli("ask", "--questions", "run.py", "--output", "a.jsonl", GEMINI_API_KEY="sekret")
    assert "run.py index" in one_line_error(result)
    assert "sekret" not in result.stdout + result.stderr


def test_eval_needs_no_key(cli):
    assert "config.json" in one_line_error(cli("eval", "--labels", ".", "--output", "m.json"))


def test_eval_live_needs_key(cli):
    assert "GEMINI_API_KEY" in one_line_error(cli("eval", "--labels", ".", "--output", "m.json", "--live"))


def test_bad_number_is_one_line(cli):
    result = cli("index", "--input", ".", GEMINI_API_KEY="k", RIS_RPM="many")
    assert "RIS_RPM" in one_line_error(result)


def test_env_file_with_bom_and_env_override(tmp_path, monkeypatch):
    for name in ["GEMINI_API_KEY", *config.DEFAULTS]:
        monkeypatch.delenv(name, raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text('# c\nGEMINI_API_KEY="abc"\nRIS_RPM=5\nRIS_MODEL=from-file\n', encoding="utf-8-sig")
    monkeypatch.setenv("RIS_MODEL", "from-env")
    cfg = config.load(env_file)
    assert (cfg["GEMINI_API_KEY"], cfg["RIS_RPM"], cfg["RIS_MODEL"]) == ("abc", 5, "from-env")
    assert cfg["RIS_EMBED_TPM"] == 25000
