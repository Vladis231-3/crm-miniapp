"""Весь pytest и единый порог покрытия с ограниченным временем жизни процессов.

Старые unittest-наборы импортируют FastAPI и модели заново в каждом тесте.
Один длинный процесс удерживает несколько ГБ. Разделяем только по узлам pytest,
сверяем перечень запущенных тестов и собираем общее покрытие приложения.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2] / "backend"
GROUP_SIZE = 60


def run_group(directory: Path, offset: int) -> int:
    import pytest

    sys.path.insert(0, str(BACKEND))
    manifest = directory / "tests.json"
    selected: list[str] = []
    started: list[str] = []

    class Slice:
        @pytest.hookimpl(trylast=True)
        def pytest_collection_modifyitems(self, config, items):
            ids = [item.nodeid for item in items]
            if not ids or len(ids) != len(set(ids)):
                raise pytest.UsageError("Пустой набор или повторяющиеся идентификаторы тестов")
            if offset == 0:
                manifest.write_text(json.dumps(ids), encoding="utf-8")
            elif ids != json.loads(manifest.read_text(encoding="utf-8")):
                raise pytest.UsageError("Изменился состав или порядок тестов между запусками")
            end = min(offset + GROUP_SIZE, len(ids))
            selected.extend(ids[offset:end])
            print(f"\nПроверки {offset + 1}–{end} из {len(ids)}", flush=True)
            config.hook.pytest_deselected(items=items[:offset] + items[end:])
            items[:] = items[offset:end]

        def pytest_runtest_logstart(self, nodeid, location):
            started.append(nodeid)

    code = pytest.main(["tests", "-q", "--tb=short", "-rs"], plugins=[Slice()])
    if not code and started != selected:
        raise RuntimeError("pytest выполнил неполный набор тестов")
    return int(code)


def run_all() -> int:
    failed = False
    with tempfile.TemporaryDirectory(prefix="atmosfera-coverage-") as work:
        root = Path(work)
        env = dict(os.environ, COVERAGE_FILE=str(root / ".coverage"), PYTHONUTF8="1",
                   PYTHON_DOTENV_DISABLED="1", PYTHONHASHSEED="0", PERSISTENT_DATA_DIR=work)
        for key in ("DATABASE_URL", "POSTGRES_URL", "BACKEND_DATABASE_URL", "PYTEST_ADDOPTS"):
            env.pop(key, None)
        coverage = [sys.executable, "-m", "coverage"]
        total = 1
        offset = 0
        while offset < total:
            cmd = [*coverage, "run", "--append", "--source=app", str(Path(__file__).resolve()),
                   "--part", work, str(offset)]
            code = subprocess.run(cmd, cwd=BACKEND, env=env, check=False).returncode
            if code not in (0, 1):
                return code
            failed |= code != 0
            total = len(json.loads((root / "tests.json").read_text(encoding="utf-8")))
            offset += GROUP_SIZE
        result = subprocess.run(
            [*coverage, "report", "--fail-under=70", "--precision=2"], cwd=BACKEND, env=env, check=False,
        )
        print(f"Всего проверок в наборе — {total}", flush=True)
        return int(failed or result.returncode != 0)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--part":
        raise SystemExit(run_group(Path(sys.argv[2]), int(sys.argv[3])))
    raise SystemExit(run_all())
