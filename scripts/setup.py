"""Prepara o computador: ambiente Python, navegador de renderização, skill e fotos do Drive.

  python3 scripts/setup.py
Pode rodar de novo a qualquer momento.
"""
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

if sys.version_info < (3, 10):
    sys.exit("O KV precisa do Python 3.10 ou mais novo. Baixe em https://www.python.org/downloads/")
if not PYTHON.exists():
    venv.create(ROOT / ".venv", with_pip=True)


def run(*args):
    subprocess.run([str(PYTHON), *args], cwd=ROOT, check=True)


run("-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", "requirements.txt")
run("-m", "playwright", "install", "chromium")
skill = Path.home() / ".claude/skills/kv-lierson"
skill.mkdir(parents=True, exist_ok=True)
shutil.copy2(ROOT / ".claude/skills/kv-lierson/SKILL.md", skill / "SKILL.md")
run("scripts/photos.py", "link")
print(f"KV Lierson pronto em {ROOT}. No Claude Code: /kv-lierson <tema>")
