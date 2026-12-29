"""PROJECT_MAP.md — автогенератор карты проекта.

Режимы:
    python scripts/generate_project_map.py            # сгенерировать один раз и выйти
    python scripts/generate_project_map.py --watch    # следить за изменениями и перегенерировать
    python scripts/generate_project_map.py --watch --interval 2
    python scripts/generate_project_map.py --install-hook  # установить git pre-commit хук

Карта перезаписывается только при реальном изменении содержимого,
поэтому watcher не зацикливается сам на себя.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import os
import re
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "PROJECT_MAP.md"
LOCK_FILE = ROOT / "scripts" / ".project-map-watch.lock"

# ---- фильтры: что НЕ попадает в карту ----
EXCLUDE_DIRS = {
    ".git", ".codex", ".kiro", ".mimocode", ".opencode", ".vscode",
    ".vercel", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache",
    "node_modules", "dist", "build", "out", ".venv", "venv", "env",
    "runtime", "uploads", "assets", ".backups", ".skill-staging", ".mcacp", ".postman",
    "_backup", "showreel", ".cache", "coverage", "htmlcov",
}
# поддеревья, которые отбрасываются целиком (результаты сборки, БД, логи)
EXCLUDE_SUBTREE_PREFIXES = (
    "backend/data", "data", "desktop/build", "portable/app", "portable/data",
    "training/backend", "audit/reports",
)
EXCLUDE_EXT = {
    ".pyc", ".pyo", ".sqlite3", ".sqlite3-shm", ".sqlite3-wal", ".db",
    ".log", ".exe", ".ico", ".png", ".jpg", ".jpeg", ".gif", ".webp",
    ".svg", ".woff", ".woff2", ".ttf", ".eot", ".map", ".tgz", ".pdf",
    ".xlsx", ".xls", ".zip", ".7z", ".dll", ".pdb", ".bak",
    ".sqlite", ".sqlite-wal", ".sqlite-shm", ".pem", ".key", ".dump", ".lock", ".status",
}
EXCLUDE_FILES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", ".env", ".env.bak", "PROJECT_MAP.md"}
EXCLUDE_PREFIXES = ("_distill_", "__dream_", ".coverage", "diag_", ".npmrc", ".pypirc")
ROOT_LOCAL = ("piggy_", "piggy-", "task.id")
SCAN_EXTS = {".py", ".ts", ".tsx", ".js", ".mjs", ".cjs"}

ROUTE_METHODS = {"get", "post", "put", "delete", "patch", "api_route", "websocket"}
TS_PATTERNS = [
    re.compile(r"^export default (?:async )?function (\w+)"),
    re.compile(r"^export (?:async )?function (\w+)"),
    re.compile(r"^export const (\w+)\b"),
    re.compile(r"^export default (\w+)\b"),
    re.compile(r"^(?:async )?function (\w+)"),
    re.compile(r"^const (\w+) = "),
]


# --------------------------------------------------------------------------
# сбор файлов
# --------------------------------------------------------------------------
def excluded_subtree(rel: Path) -> bool:
    rels = rel.as_posix()
    for p in EXCLUDE_SUBTREE_PREFIXES:
        if rels == p or rels.startswith(p + "/"):
            return True
    return False


def collect_files() -> list[Path]:
    files = []
    for dirpath, dirnames, filenames in os_walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        rel_dir = Path(dirpath).relative_to(ROOT)
        if excluded_subtree(rel_dir):
            dirnames[:] = []
            continue
        for fname in filenames:
            rel = rel_dir / fname
            if excluded_subtree(rel):
                continue
            if fname in EXCLUDE_FILES:
                continue
            normalized = fname.lower()
            if normalized.startswith(EXCLUDE_PREFIXES) or ".bak." in normalized:
                continue
            if len(rel.parts) == 1 and normalized.startswith(ROOT_LOCAL):
                continue
            if normalized.startswith(".env") and normalized != ".env.example":
                continue
            if (ROOT / rel).is_symlink():
                continue
            if rel.suffix.lower() in EXCLUDE_EXT:
                continue
            files.append(rel)
    return sorted(files, key=lambda p: p.as_posix().lower())


def os_walk(root: Path):
    import os
    return os.walk(root, topdown=True)


# --------------------------------------------------------------------------
# защита от дублей watcher'а (lock-файл с PID)
# --------------------------------------------------------------------------
def _is_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        import ctypes

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        handle = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return False
        ctypes.windll.kernel32.CloseHandle(handle)
        return True
    except OSError:
        return False


def acquire_lock() -> bool:
    if LOCK_FILE.exists():
        try:
            pid = int(LOCK_FILE.read_text(encoding="utf-8").strip() or "-1")
        except ValueError:
            pid = -1
        if _is_alive(pid):
            print(f"[map] watcher уже запущен (PID {pid}) \u2014 выходим")
            return False
        try:
            LOCK_FILE.unlink()
        except OSError:
            pass
    LOCK_FILE.write_text(str(os.getpid()), encoding="utf-8")
    return True


def release_lock() -> None:
    try:
        LOCK_FILE.unlink(missing_ok=True)
    except OSError:
        pass


def snapshot(files: list[Path]) -> str:
    h = hashlib.sha256()
    for rel in files:
        try:
            st = (ROOT / rel).stat()
            h.update(f"{rel.as_posix()}|{st.st_size}|{st.st_mtime_ns}\n".encode())
        except OSError:
            pass
    return h.hexdigest()


# --------------------------------------------------------------------------
# извлечение сигнатур из Python
# --------------------------------------------------------------------------
def _route(decorator: ast.expr, handler: str) -> str | None:
    if not isinstance(decorator, ast.Call) or not isinstance(decorator.func, ast.Attribute):
        return None
    target = decorator.func
    if not isinstance(target.value, ast.Name) or target.value.id not in {"app", "router"}:
        return None
    if target.attr not in ROUTE_METHODS:
        return None
    path = decorator.args[0] if decorator.args else next(
        (kw.value for kw in decorator.keywords if kw.arg == "path"), None
    )
    if isinstance(path, ast.Constant) and isinstance(path.value, str):
        label = path.value
    else:
        label = ast.unparse(path) if path is not None else "?"
    return f"`{target.attr.upper()} {label}` -> `{handler}` (декоратор: стр. {decorator.lineno})"


def _signature(node: ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef, name: str) -> str:
    params = getattr(node, "type_params", ())
    if params:
        name += "[" + ", ".join(ast.unparse(p) for p in params) + "]"
    if isinstance(node, ast.ClassDef):
        bases = ", ".join(ast.unparse(b) for b in [*node.bases, *node.keywords])
        return f"class {name}({bases}):" if bases else f"class {name}:"
    prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
    result = f" -> {ast.unparse(node.returns)}" if node.returns else ""
    return f"{prefix} {name}({ast.unparse(node.args)}){result}:"


def extract_python(rel: Path) -> tuple[list[str], list[str]]:
    """Индексируем объявления, не выполняя код и не включая тела функций."""
    try:
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8-sig"), filename=rel.as_posix())
    except SyntaxError as exc:
        # Watcher может застать файл посреди редактирования.
        return [], [f"Не удалось разобрать Python (стр. {exc.lineno or 1})."]
    except UnicodeError:
        return [], ["Не удалось прочитать Python в UTF-8."]
    routes: list[str] = []
    definitions: list[str] = []
    parents: list[ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef] = []
    nodes = (n for n in ast.walk(tree) if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)))
    for node in sorted(nodes, key=lambda n: n.lineno):
        while parents and (parents[-1].end_lineno or 0) < node.lineno:
            parents.pop()
        parents.append(node)
        name = ".".join(parent.name for parent in parents)
        if not isinstance(node, ast.ClassDef):
            for entry in node.decorator_list:
                if route := _route(entry, name):
                    routes.append(route)
        signature = _signature(node, name).replace("`", r"\x60")
        definitions.append(f"`{signature}` (стр. {node.lineno})")
    return routes, definitions


# --------------------------------------------------------------------------
# извлечение из TS/TSX/JS
# --------------------------------------------------------------------------
def extract_ts(rel: Path) -> list[str]:
    text = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
    entries: list[str] = []
    for i, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        for pat in TS_PATTERNS:
            m = pat.match(stripped)
            if m:
                exported = stripped.startswith("export")
                name = m.group(1)
                entries.append(f"`{name}` (стр. {i})" + ("" if exported else " — локальный"))
                break
    return entries


# --------------------------------------------------------------------------
# дерево каталогов
# --------------------------------------------------------------------------
def build_nodes(rel_paths: list[Path]) -> dict:
    root: dict = {}
    for rp in rel_paths:
        node = root
        for p in rp.parts[:-1]:
            node = node.setdefault(p, {})
        node[rp.parts[-1]] = None
    return root


def _count_files(node: dict) -> int:
    return sum(1 if v is None else _count_files(v) for v in node.values())


def render_tree_lines(node: dict, prefix: str = "") -> list[str]:
    lines: list[str] = []
    keys = sorted(node.keys(), key=lambda k: (node[k] is None, k.lower()))
    for idx, k in enumerate(keys):
        last = idx == len(keys) - 1
        child = node[k]
        conn = "\u2514\u2500\u2500 " if last else "\u251c\u2500\u2500 "
        lines.append(prefix + conn + k + ("/" if child is not None else ""))
        if child is not None:
            if k == "ui" and all(v is None for v in child.values()):
                lines.append(
                    prefix + ("    " if last else "\u2502   ")
                    + f"\u2514\u2500\u2500 ({_count_files(child)} shadcn/ui-файлов \u2014 не индексируются)"
                )
            else:
                lines.extend(render_tree_lines(child, prefix + ("    " if last else "\u2502   ")))
    return lines


# --------------------------------------------------------------------------
# секции карты
# --------------------------------------------------------------------------
def render_mermaid() -> list[str]:
    def has(folder: str) -> bool:
        return (ROOT / folder).is_dir()

    out = ["graph TD"]
    out.append('    BE["backend/ \u2014 FastAPI + SQLAlchemy"] --> DB[("PostgreSQL / SQLite")]')
    if has("backend"):
        out.append('    BOT["backend/bot.py \u2014 Telegram polling-бот"] --> DB')
    if has("frontend"):
        out.append('    FE["frontend/ \u2014 CRM-минапп (React/Vite): admin/owner/worker/client/accountant"] -->|HTTP /api| BE')
    if has("carwash"):
        out.append('    CWS["carwash/ \u2014 лендинг автомойки (React)"] -->|HTTP| BE')
    if has("Showcase"):
        out.append('    SHOW["Showcase/ \u2014 лендинг-витрина (React)"] -->|HTTP| BE')
    if has("api"):
        out.append('    API["api/ \u2014 Vercel serverless (api/index.py)"] --> BE')
    if has("native"):
        out.append('    EL["native/electron/ — Windows-десктоп (Electron)"] -->|HTTP 127.0.0.1| BE')
    if (ROOT / "crm_queue.py").is_file():
        out.append('    QUEUE["crm_queue.py — Vercel Queues"] --> BE')
    return out


def _file_lines(rel: Path) -> int:
    try:
        return len((ROOT / rel).read_text(encoding="utf-8", errors="replace").splitlines())
    except OSError:
        return 0


def _section_for_files(
    files: list[Path], title: str, *, indexed: dict[Path, tuple[list[str], list[str]]] | None = None,
) -> list[str]:
    if not files:
        return []
    out = [f"## {title}", ""]
    for rel in files:
        rels = rel.as_posix()
        if "/components/ui/" in rels or rels.endswith("/components/ui"):
            continue
        nl = _file_lines(rel)
        out.append(f"### {rels} ({nl} строк)")
        if rel.suffix == ".py":
            routes, defs = indexed[rel] if indexed and rel in indexed else extract_python(rel)
            if routes:
                out.append("")
                out.append(f"Роуты ({len(routes)}):")
                out.append("")
                out.append("```")
                out.extend(f"  {r}" for r in routes)
                out.append("```")
            if defs:
                out.append("")
                out.append(f"Классы и функции ({len(defs)}):")
                out.append("")
                out.extend(f"- {d}" for d in defs)
        elif rel.suffix in {".ts", ".tsx", ".js", ".mjs", ".cjs"}:
            entries = extract_ts(rel)
            if entries:
                out.append("")
                out.extend(f"- {e}" for e in entries)
        out.append("")
    return out


def render_map(files: list[Path]) -> str:
    scan_files = [f for f in files if f.suffix in SCAN_EXTS]
    total_lines = sum(_file_lines(f) for f in scan_files)
    by_ext: dict[str, int] = {}
    for f in scan_files:
        by_ext[f.suffix] = by_ext.get(f.suffix, 0) + 1

    lines: list[str] = []
    lines.append("# PROJECT_MAP \u2014 карта проекта")
    lines.append("")
    lines.append(f"> Автосгенерировано {datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}. **НЕ РЕДАКТИРОВАТЬ ВРУЧНУЮ.**")
    lines.append("")
    lines.append("**Обновление:**")
    lines.append("")
    lines.append("```")
    lines.append("python scripts/generate_project_map.py            # один раз")
    lines.append("scripts\\watch-project-map.bat                    # фоновый вотчер (перезапускается при изменениях)")
    lines.append("python scripts/generate_project_map.py --install-hook  # git pre-commit хук (обновляет карту при коммите)")
    lines.append("```")
    lines.append("")
    lines.append("## Статистика")
    lines.append("")
    backend_index = {
        f: extract_python(f)
        for f in scan_files if f.parts[:2] == ("backend", "app") and f.suffix == ".py"
    }
    api_count = sum(len(routes) for routes, _ in backend_index.values())
    lines.append(f"- Файлов кода: **{len(scan_files)}**")
    lines.append(f"- Декораторов FastAPI: **{api_count}**")
    lines.append(f"- Строк кода: **{total_lines:,}**".replace(",", " "))
    if by_ext:
        lines.append("- По расширениям: " + ", ".join(f"`{k}`: {v}" for k, v in sorted(by_ext.items())))
    lines.append("")
    lines.append("## Архитектура")
    lines.append("")
    lines.append("```mermaid")
    lines.extend(render_mermaid())
    lines.append("```")
    lines.append("")
    lines.append("## Дерево каталогов")
    lines.append("")
    lines.append("```")
    lines.append(ROOT.name + "/")
    lines.extend(render_tree_lines(build_nodes(files)))
    lines.append("```")
    lines.append("")

    backend = [f for f in scan_files if f.parts[:1] == ("backend",)]
    frontend = [f for f in scan_files if f.parts[:2] == ("frontend", "src") and f.suffix in {".ts", ".tsx"}]
    carwash = [f for f in scan_files if f.parts[:2] == ("carwash", "src") and f.suffix in {".ts", ".tsx"}]
    showcase = [f for f in scan_files if f.parts[:2] == ("Showcase", "src") and f.suffix in {".ts", ".tsx"}]
    api_files = [f for f in scan_files if f.parts[:1] == ("api",)]
    electron = [f for f in scan_files if f.parts[:2] == ("native", "electron")]
    desktop = [f for f in scan_files if f.parts[:1] == ("desktop",)]
    training = [f for f in scan_files if f.parts[:3] == ("training", "frontend", "src")]
    demo = [f for f in scan_files if f.parts[:2] == ("fa", "src")]
    scripts_list = [f for f in scan_files if f.parts[:1] == ("scripts",) or f.parts[:2] == ("audit", "scripts")]
    root_files = [f for f in scan_files if len(f.parts) == 1 and f.name not in EXCLUDE_FILES]

    lines.extend(_section_for_files(backend, "Backend (Python)", indexed=backend_index))
    lines.extend(_section_for_files(frontend, "Frontend \u2014 CRM-минапп (frontend/src)") or _section_for_files(frontend, "Frontend"))
    lines.extend(_section_for_files(carwash, "Carwash \u2014 лендинг (carwash/src)"))
    lines.extend(_section_for_files(showcase, "Showcase \u2014 лендинг (Showcase/src)"))
    lines.extend(_section_for_files(api_files, "API (Vercel serverless)"))
    lines.extend(_section_for_files(electron, "Native (Electron)"))
    lines.extend(_section_for_files(desktop, "Desktop (PyInstaller)"))
    lines.extend(_section_for_files(training, "Учебная сборка (training/frontend)"))
    lines.extend(_section_for_files(demo, "Автономная демонстрация (fa)"))

    if scripts_list or root_files:
        lines.append("## Скрипты и корневые файлы")
        lines.append("")
        for f in scripts_list + root_files:
            lines.append(f"- `{f.as_posix()}`")
        lines.append("")

    recent = sorted(files, key=lambda p: (ROOT / p).stat().st_mtime, reverse=True)[:15]
    lines.append("## Недавно изменённые файлы")
    lines.append("")
    for f in recent:
        t = datetime.fromtimestamp((ROOT / f).stat().st_mtime, UTC).strftime("%Y-%m-%d %H:%M UTC")
        lines.append(f"- `{f.as_posix()}` ({t})")
    lines.append("")

    return "\n".join(lines)


# --------------------------------------------------------------------------
# git pre-commit hook
# --------------------------------------------------------------------------
HOOK_SCRIPT = """#!/bin/sh
# Автообновление PROJECT_MAP.md при коммите (создан: scripts/generate_project_map.py --install-hook)
root=$(git rev-parse --show-toplevel) || exit 0
cd "$root" || exit 0
if [ -f scripts/generate_project_map.py ]; then
  python scripts/generate_project_map.py >/dev/null 2>&1 || true
  git add PROJECT_MAP.md 2>/dev/null || true
fi
exit 0
"""


def install_hook() -> bool:
    hooks = ROOT / ".git" / "hooks"
    if not hooks.is_dir():
        print("[map] нет каталога .git/hooks \u2014 хук не установлен")
        return False
    hook = hooks / "pre-commit"
    hook.write_text(HOOK_SCRIPT, encoding="utf-8", newline="\n")
    print(f"[map] pre-commit хук установлен: {hook}")
    return True


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def _strip_stamp(text: str) -> str:
    return "\n".join(l for l in text.splitlines() if not l.startswith("> Автосгенерировано "))


def regenerate(quiet: bool = False) -> None:
    files = collect_files()
    content = render_map(files)
    old = OUT.read_text(encoding="utf-8") if OUT.exists() else None
    if old is None or _strip_stamp(old) != _strip_stamp(content):
        OUT.write_text(content, encoding="utf-8", newline="\n")
        print(f"[map] PROJECT_MAP.md обновлён ({len(files)} файлов, {len(content.encode('utf-8'))} байт)")
    elif not quiet:
        print("[map] изменений нет \u2014 карта актуальна")


def main() -> int:
    sys.stdout.reconfigure(line_buffering=True)  # для логов watcher'а при редиректе
    ap = argparse.ArgumentParser(description="Генератор PROJECT_MAP.md")
    ap.add_argument("--watch", action="store_true", help="следить за изменениями и перегенерировать")
    ap.add_argument("--interval", type=float, default=2.0, help="интервал опроса в секундах (по умолчанию 2)")
    ap.add_argument("--install-hook", action="store_true", help="установить git pre-commit хук")
    ap.add_argument("--quiet", action="store_true", help="не печатать лишнего")
    args = ap.parse_args()

    if args.install_hook:
        install_hook()

    regenerate(args.quiet)
    if not args.watch:
        return 0

    if not acquire_lock():
        return 0
    print(f"[map] watcher запущен (интервал {args.interval} c, PID {os.getpid()}). Ctrl+C \u2014 выход.")
    try:
        last = snapshot(collect_files())
        while True:
            time.sleep(args.interval)
            try:
                cur = snapshot(collect_files())
            except OSError:
                continue
            if cur != last:
                time.sleep(1.0)
                last = snapshot(collect_files())
                try:
                    regenerate(quiet=True)
                except Exception as exc:  # noqa: BLE001
                    print(f"[map] ошибка: {exc}")
    finally:
        release_lock()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n[map] остановлен")
        sys.exit(0)
