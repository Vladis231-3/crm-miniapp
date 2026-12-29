"""Build the React application and PyInstaller onedir bundle from a clean staging area."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
DESKTOP = ROOT / "desktop"
NATIVE = ROOT / "native" / "electron"
BUNDLE = "atmosfera-backend"


def run(*args, cwd=ROOT, env=None) -> None:
    subprocess.run([str(x) for x in args], cwd=cwd, env=env, check=True)


def metadata() -> dict:
    version = json.loads((NATIVE / "package.json").read_text(encoding="utf-8"))["version"]
    commit = "source"
    if (ROOT / ".git").exists() and shutil.which("git"):
        commit = subprocess.check_output(
            ["git", "rev-parse", "--short=12", "HEAD"], cwd=ROOT, text=True,
        ).strip()
        if subprocess.check_output(["git", "status", "--porcelain", "--", "backend", "frontend/src",
                                    "desktop", "native/electron/src"], cwd=ROOT):
            commit += "-dirty"
    return {"version": version, "commit": commit, "build": uuid4().hex}


def verify(bundle: Path) -> None:
    for name in (
        "atmosfera-backend.exe", "_internal/frontend/dist/index.html",
        "_internal/app/assets/fonts/NotoSans-Regular.ttf", "_internal/desktop-build.json",
    ):
        if not (bundle / name).is_file():
            raise SystemExit(f"Неполная сборка, нет файла {name}")
    if not any((bundle / "_internal/frontend/dist/assets").glob("*.js")):
        raise SystemExit("В сборке отсутствуют скрипты CRM.")
    for item in bundle.rglob("*"):
        if (item.name.startswith(".env") or item.name.endswith((".sqlite3", ".db", ".sqlite"))
                or item == bundle / "data"):
            raise SystemExit(f"В каталоге сборки найдены локальные данные. Проверьте {bundle}")


def install(source: Path, destination: Path) -> None:
    # Не удаляем предыдущий каталог и не затрагиваем .env или data рядом с ним.
    verify(source)
    if destination.exists():
        verify(destination)
        previous = destination.with_name(f"{BUNDLE}.previous-{uuid4().hex[:8]}")
        destination.rename(previous)
    else:
        previous = None
    try:
        source.rename(destination)
    except OSError:
        if previous is not None:
            previous.rename(destination)
        raise
    print(f"Готово: {destination}")


def build(portable: bool) -> None:
    if sys.version_info[:2] != (3, 12) or sys.platform != "win32":
        raise SystemExit("Для сборки требуется Python 3.12 под Windows.")
    npm = shutil.which("npm.cmd")
    if not npm or not (ROOT / "backend/app/main.py").is_file() or not (ROOT / "frontend/package-lock.json").is_file():
        raise SystemExit("Проверьте Node.js, npm, папки backend и frontend в корне проекта.")
    output = ROOT / "portable" / "app" if portable else DESKTOP / "dist"
    output.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONUTF8="1", PYTHON_DOTENV_DISABLED="1", VITE_API_BASE_URL="",
               VITE_MOCK_INIT_DATA="", VITE_DESKTOP_BUILD="true", PYTHONDONTWRITEBYTECODE="1")
    for name in ("BACKEND_DATABASE_URL", "DATABASE_URL", "POSTGRES_URL", "PYTHONPATH", "PYTHONHOME"):
        env.pop(name, None)
    venv = DESKTOP / ".venv"
    python = venv / "Scripts" / "python.exe"
    if not python.is_file():
        run(sys.executable, "-m", "venv", venv, env=env)
    run(python, "-m", "pip", "install", "--disable-pip-version-check", "--no-input",
        "-r", ROOT / "backend/requirements.txt", "pyinstaller==6.21.0", env=env)
    with tempfile.TemporaryDirectory(prefix="stage-", dir=output) as temp:
        stage = Path(temp)
        frontend = stage / "frontend"
        frontend.mkdir()
        for name in ("src", "public"):
            shutil.copytree(ROOT / "frontend" / name, frontend / name, ignore=shutil.ignore_patterns(".env*", "*.log"))
        for name in ("index.html", "package.json", "package-lock.json", "vite.config.ts", "tsconfig.json", "postcss.config.mjs"):
            shutil.copyfile(ROOT / "frontend" / name, frontend / name)
        run(npm, "ci", "--no-audit", "--no-fund", cwd=frontend, env=env)
        run(npm, "run", "typecheck", cwd=frontend, env=env)
        run(npm, "run", "build", cwd=frontend, env=env)

        manifest = stage / "desktop-build.json"
        manifest.write_text(json.dumps(metadata()), encoding="utf-8")
        env.update(ATMOSFERA_FRONTEND_DIST=str(frontend / "dist"), ATMOSFERA_MANIFEST=str(manifest),
                   PERSISTENT_DATA_DIR=str(stage / "scratch"), DATABASE_URL="sqlite:///:memory:")
        run(python, "-m", "PyInstaller", "--distpath", stage / "out", "--workpath", stage / "work",
            "--noconfirm", DESKTOP / "atmosfera-backend.spec", env=env)
        install(stage / "out" / BUNDLE, output / BUNDLE)


if __name__ == "__main__":
    # В канале npm/CI системная cp1252 не кодирует русский текст и пути.
    # PYTHONUTF8 в build() действует только на дочерние процессы.
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and not stream.isatty():
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser()
    parser.add_argument("--portable", action="store_true", help="Собрать сервер для portable/start.bat")
    build(parser.parse_args().portable)
