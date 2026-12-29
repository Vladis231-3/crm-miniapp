"""Дрейф контрактов фронт↔бэк (Фаза 4.1).

A. Вызовы фронта без роута бэка (сломанные вызовы!) — с учётом метода где видно.
B. Роуты бэка без вызывателей во фронте (кандидаты в мёртвый API / тень тестов).

Эвристики задокументированы в коде; вывод: audit/reports/api_drift.md
Запуск из корня репо: python audit/scripts/check_api_drift.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

if __package__:
    from .route_matrix import route_nodes
else:
    from route_matrix import route_nodes

REPO = Path(__file__).resolve().parents[2]
FRONTEND_SRC = REPO / "frontend" / "src"
CARWASH_SRC = REPO / "carwash" / "src"
SHOWCASE_SRC = REPO / "Showcase" / "src"
TRAINING_LANDING = REPO / "training" / "frontend" / "src" / "app" / "components" / "landing"
MAIN = REPO / "backend" / "app" / "main.py"

URL_RE = re.compile(r"""['"`](\/api\/[^'"`\s]*)['"`]""")
METHOD_RE = re.compile(r"""method\s*:\s*['"](GET|POST|PUT|PATCH|DELETE)['"]""")
# Поддерживаем многострочные типы, в том числе Array<Omit<T, ...> & {...}>.
_GENERICS = r"[^<>]*"
for _ in range(3):
    _GENERICS = rf"[^<>]*(?:<{_GENERICS}>[^<>]*)*"
NEXT_CALL_RE = re.compile(
    rf"\b(apiRequest|apiDownload|useFinanceQuery|financePath|payrollPath|fetch)\s*(?:<{_GENERICS}>)?\s*\("
)


def normalize(path: str) -> str:
    path = path.split("?", 1)[0].rstrip("/") or "/"
    path = re.sub(r"\$\{[^}]*\}", "{id}", path)
    path = re.sub(r"/\d+(\/|$)", r"/{id}\1", path)
    path = re.sub(r"\{[^{}]*\}", "{id}", path)
    return path


def request_args(text: str, url_start: int) -> tuple[str, str] | None:
    """Найти второй аргумент того же вызова, включая вложенные объекты и функции."""
    matches = list(NEXT_CALL_RE.finditer(text, max(0, url_start - 4096), url_start))
    if not matches:
        return None
    call = matches[-1]
    begin = call.end()
    closing = {"(": ")", "[": "]", "{": "}"}
    stack = [")"]
    quote = ""
    second = None
    k = begin
    while k < min(len(text), url_start + 8192):
        ch = text[k]
        if quote:
            if ch == "\\":
                k += 1
            elif ch == quote:
                quote = ""
        elif ch in "\"'`":
            quote = ch
        elif text.startswith("//", k):
            k = text.find("\n", k + 2)
            if k < 0:
                return None
        elif text.startswith("/*", k):
            k = text.find("*/", k + 2)
            if k < 0:
                return None
            k += 1
        elif ch in closing:
            stack.append(closing[ch])
        elif ch in ")]}":
            if stack.pop() != ch:
                return None
            if not stack:
                if k <= url_start:
                    return None
                return call.group(1), text[second:k] if second is not None else ""
        elif ch == "," and len(stack) == 1:
            if k < url_start:
                return None
            if second is not None:
                return call.group(1), text[second:k]
            second = k + 1
        k += 1
    return None


def call_method(text: str, url_start: int, url_end: int) -> str:
    """Для переменного URL или метода не подставляем GET из соседнего вызова."""
    args = request_args(text, url_start)
    if not args:
        return "DYNAMIC"
    name, options = args
    if name in {"apiDownload", "useFinanceQuery", "financePath", "payrollPath"}:
        return "GET"
    if name == "apiRequest" and re.search(r"\bbody\s*:\s*JSON\s*\.\s*stringify\s*\(", options):
        raise ValueError(f"Двойное кодирование {text[url_start:url_end]} в apiRequest")
    method = METHOD_RE.search(options)
    if method:
        return method.group(1)
    if re.search(r"\bmethod\b", options) or (options.strip() and not options.strip().startswith("{")):
        return "DYNAMIC"
    return "GET"


def frontend_calls() -> dict[tuple[str, str], list[str]]:
    """(METHOD, path) -> [file:line, ...]. Метод — из того же вызова."""
    found: dict[tuple[str, str], list[str]] = {}
    for root in (FRONTEND_SRC, CARWASH_SRC, SHOWCASE_SRC, TRAINING_LANDING):
        if not root.exists():
            continue
        for path in sorted(root.rglob("*")):
            if path.suffix not in (".ts", ".tsx") or "node_modules" in path.parts:
                continue
            if ".test." in path.name or ".bak." in path.name:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for match in URL_RE.finditer(text):
                raw = match.group(1)
                if re.search(r"(?:[!=]==?|[!=]=)\s*$", text[max(0, match.start() - 12):match.start()]):
                    continue
                loc = f"{path.relative_to(REPO).as_posix()}:{text[: match.start()].count(chr(10)) + 1}"
                try:
                    method = call_method(text, match.start(), match.end())
                except ValueError as exc:
                    raise ValueError(f"{loc} — {exc}") from exc
                key = (method, normalize(raw))
                found.setdefault(key, []).append(loc)
    return found


def backend_routes() -> dict[tuple[str, str], str]:
    """(METHOD, path) -> handler (main.py + T7-роутеры)."""
    routes: dict[tuple[str, str], str] = {}
    sources = [MAIN] + sorted(
        path
        for path in (REPO / "backend" / "app" / "routers").glob("*.py")
        if path.name != "__init__.py"
    )
    for method, path, node in route_nodes(sources):
        key = (method, normalize(path) if path.startswith("/") else path)
        if key in routes:
            raise ValueError(f"Повтор маршрута {method} {path} в {routes[key]} и {node.name}")
        routes[key] = node.name
    return routes


def main() -> int:
    calls = frontend_calls()
    routes = backend_routes()
    route_keys = set(routes)

    dynamic = sorted(
        (key, locs) for key, locs in calls.items() if key[0] == "DYNAMIC"
    )
    calls = {key: locs for key, locs in calls.items() if key[0] != "DYNAMIC"}
    broken = sorted(
        (key, locs) for key, locs in calls.items() if key not in route_keys
    )
    # второй шанс без учёта метода: путь есть, но метод другой
    paths_only = {path for _, path in route_keys}
    truly_broken = []
    method_mismatch = []
    for (method, path), locs in broken:
        if path in paths_only:
            have = sorted(m for m, p in route_keys if p == path)
            method_mismatch.append(((method, path), have, locs))
        else:
            truly_broken.append(((method, path), locs))

    call_paths = {path for _, path in calls} | {key[1] for key, _ in dynamic}
    orphan_routes = sorted(
        (key, handler)
        for key, handler in routes.items()
        if key[1] not in call_paths
    )

    out = REPO / "audit" / "reports" / "api_drift.md"
    lines = [
        "# API drift — фронт↔бэк (статика, эвристика)",
        "",
        f"Вызовов фронта: **{len(calls)}** (CRM, carwash, Showcase и учебный лендинг).",
        f"Роутов бэка: **{len(routes)}**.",
        "",
        f"## A. Вызовы без роута: {len(truly_broken)}",
        "",
    ]
    if truly_broken:
        lines.append("| Method | Path | Где |")
        lines.append("|---|---|---|")
        for (method, path), locs in truly_broken:
            lines.append(f"| {method} | `{path}` | {locs[0]} |")
    else:
        lines.append("Для всех распознанных вызовов найден маршрут.")
    lines += ["", f"## B. Метод не совпал: {len(method_mismatch)}", ""]
    if method_mismatch:
        lines.append("| Фронт | Роут имеет | Где |")
        lines.append("|---|---|---|")
        for (method, path), have, locs in method_mismatch:
            lines.append(f"| {method} `{path}` | {', '.join(have)} | {locs[0]} |")
    else:
        lines.append("Чисто.")
    lines += ["", f"## C. Роуты без вызывателей фронта: {len(orphan_routes)}", ""]
    lines.append("(живут за счёт других клиентов/тестов либо мёртвые — см. B-002)")
    lines.append("")
    lines.append("| Method | Path | Handler |")
    lines.append("|---|---|---|")
    for (method, path), handler in orphan_routes:
        lines.append(f"| {method} | `{path}` | {handler} |")
    lines += ["", f"## D. Динамические URL (вне вердикта): {len(dynamic)}", ""]
    lines.append("Метод или путь определяется во время выполнения. Нужна проверка запроса.")
    lines.append("")
    if dynamic:
        lines.append("| Path | Где |")
        lines.append("|---|---|")
        for (_, path), locs in dynamic:
            lines.append(f"| `{path}` | {locs[0]} |")
    else:
        lines.append("Нет.")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(
        f"calls={len(calls)} routes={len(routes)} "
        f"broken={len(truly_broken)} method_mismatch={len(method_mismatch)} "
        f"orphans={len(orphan_routes)} dynamic={len(dynamic)} -> {out}"
    )
    # CI-гейт: сломанные вызовы и несовпадение методов роняют сборку.
    # Сироты (C) и динамика (D) — информационные.
    return 1 if (truly_broken or method_mismatch) else 0


if __name__ == "__main__":
    sys.exit(main())
