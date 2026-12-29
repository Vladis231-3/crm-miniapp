"""Статическая матрица маршрутов и признаков проверки доступа.

Проверяем параметры функций, вызовы проверки ролей и механизмы без сессии.
Строка отчёта сама по себе не подтверждает защищённость маршрута.

Вывод в audit/reports/route_matrix.md
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MAIN = REPO / "backend" / "app" / "main.py"
# T7: доменные роутеры сканируются вместе с монолитом (декораторы @router.*).
ROUTER_FILES = sorted((REPO / "backend" / "app" / "routers").glob("*.py"))

ROLE_CALL = "_ensure_staff_role"
SESSION_DEPS = {"_require_session", "_require_client", "_bootstrap_session"}


def _call_name(node: ast.expr) -> str:
    if isinstance(node, ast.Name):
        return node.id
    return node.attr if isinstance(node, ast.Attribute) else ""


def auth_of(func: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """Ищем сами вызовы и Depends. Комментарий или схожее имя не подходят."""
    defaults = [*func.args.defaults, *func.args.kw_defaults, *func.decorator_list]
    dependencies = {
        _call_name(node.args[0])
        for expr in defaults if expr is not None
        for node in ast.walk(expr)
        if isinstance(node, ast.Call) and _call_name(node.func) == "Depends" and node.args
    }
    roles: set[str] = set()
    calls: set[str] = set()
    markers: set[str] = set()
    for node in ast.walk(func):
        if isinstance(node, ast.Call):
            name = _call_name(node.func)
            calls.add(name)
            if name == ROLE_CALL and len(node.args) >= 2:
                values = node.args[1]
                if isinstance(values, (ast.List, ast.Set, ast.Tuple)):
                    roles.update(
                        elt.value for elt in values.elts
                        if isinstance(elt, ast.Constant) and isinstance(elt.value, str)
                    )
        elif isinstance(node, (ast.Name, ast.Attribute)):
            markers.add(_call_name(node))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            markers.add(node.value)

    if "_debug_owner_session" in dependencies:
        return "session+owner (debug)"
    if dependencies & SESSION_DEPS:
        label = "session+" + ("/".join(sorted(roles)) if roles else "?roles")
        references = {"assigned_worker_ids", "actorId", "owner_id", "telegram_chat_id", "recipient"}
        return label + (" object-check?" if markers & references else "")
    if "_optional_session" in dependencies:
        return "optional session"
    if "secure_equals" in calls:
        if "cron_secret" in markers:
            return "cron secret"
        if "telegram_webhook_secret" in calls:
            return "Telegram webhook secret"
    if "_state_is_pending_invite" in calls and "google_calendar_oauth_state" in markers:
        return "OAuth state"
    if calls & {"_resolve_user_from_init_data", "_extract_telegram_id_from_init_data"}:
        return "Telegram initData? + password" if "verify_password" in calls else "Telegram initData?"
    if "verify_password" in calls and "allow_insecure_client_auth" in markers:
        return "password + allow_insecure_client_auth"
    return "OPEN?"


def route_nodes(files: list[Path]):
    """Один набор объявлений для обоих отчётов. Код CRM не импортируется."""
    for source in files:
        tree = ast.parse(source.read_text(encoding="utf-8-sig"))
        for node in tree.body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for dec in node.decorator_list:
                if not isinstance(dec, ast.Call):
                    continue
                func = getattr(dec.func, "value", None)
                method = getattr(dec.func, "attr", "")
                if (
                    getattr(func, "id", "") not in ("app", "router")
                    or method not in ("get", "post", "put", "patch", "delete")
                ):
                    continue
                value = dec.args[0] if dec.args else next(
                    (kw.value for kw in dec.keywords if kw.arg == "path"), None
                )
                if value is None:
                    raise ValueError(f"{source.name}:{dec.lineno} — отсутствует путь")
                path = value.value if isinstance(value, ast.Constant) else f"<{ast.unparse(value)}>"
                yield method.upper(), path, node


def main() -> None:
    files = [MAIN] + [path for path in ROUTER_FILES if path.name != "__init__.py"]
    rows = [(method, path, node.name, auth_of(node)) for method, path, node in route_nodes(files)]

    out = REPO / "audit" / "reports" / "route_matrix.md"
    lines = [
        "# Route × auth matrix — статика (эвристика)",
        "",
        f"Всего декораторов: **{len(rows)}**.",
        "Показаны вызовы в коде. Полноту проверок и доступ к конкретным объектам проверяют тесты.",
        "OPEN? означает, что известная скрипту проверка не найдена. Проверьте назначение маршрута вручную.",
        "initData? и object-check? отмечают признаки обработки авторизации или данных объекта.",
        "Значение в угловых скобках определяется при запуске из настроек.",
        "",
        "| Method | Path | Handler | Auth |",
        "|---|---|---|---|",
    ]
    for method, path, name, auth in sorted(rows, key=lambda r: (r[1], r[0])):
        flag = " 🔴" if auth == "OPEN?" else ""
        lines.append(f"| {method} | `{path}` | {name} | {auth}{flag} |")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    opens = sum(1 for r in rows if r[3] == "OPEN?")
    print(f"routes={len(rows)} open_suspects={opens} -> {out}")


if __name__ == "__main__":
    sys.exit(main())
