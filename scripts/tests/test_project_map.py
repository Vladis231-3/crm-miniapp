"""Проверки генератора без запуска модулей проекта и изменения PROJECT_MAP.md."""
from __future__ import annotations

import ast
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import generate_project_map as project_map


class ProjectMapTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(project_map, "ROOT", self.root))
        self.module = Path("backend/app/example.py")
        (self.root / self.module).parent.mkdir(parents=True)

    def index(self, source: str):
        (self.root / self.module).write_text(source, encoding="utf-8-sig")
        return project_map.extract_python(self.module)

    def test_signatures_are_complete_without_function_bodies(self):
        routes, definitions = self.index(
            '''raise RuntimeError("модуль нельзя запускать")
class A:
    def one(self):
        return "внутри метода"

    def two(
        self,
        *,
        name: str = "А:Б",  # внутри комментария
    ) -> list[str]:
        return [name]

def outer():
    def inner(x=1):
        return x
    return inner()
'''
        )
        self.assertEqual(routes, [])
        self.assertEqual(definitions, [
            "`class A:` (стр. 2)",
            "`def A.one(self):` (стр. 3)",
            "`def A.two(self, *, name: str='А:Б') -> list[str]:` (стр. 6)",
            "`def outer():` (стр. 13)",
            "`def outer.inner(x=1):` (стр. 14)",
        ])

    def test_routes_share_the_correct_handler_and_ignore_example_text(self):
        routes, definitions = self.index(
            '''"""
@app.delete("/not-real")
def sample(): pass
"""
@router.post(
    "/api/test",
    response_model=Result,
)
@app.get(path=settings.alias)
async def read(value: int) -> Result:
    pass
'''
        )
        self.assertEqual(routes, [
            "`POST /api/test` -> `read` (декоратор: стр. 5)",
            "`GET settings.alias` -> `read` (декоратор: стр. 9)",
        ])
        self.assertEqual(definitions, ["`async def read(value: int) -> Result:` (стр. 10)"])

    def test_count_is_not_limited_and_a_partial_edit_does_not_stop_the_watcher(self):
        _, defs = self.index("".join(f"def f{n}(): return {n}\n" for n in range(250)))
        self.assertEqual(len(defs), 250)
        self.assertEqual(defs[-1], "`def f249():` (стр. 250)")
        routes, defs = self.index("def incomplete(\n")
        self.assertFalse(routes)
        self.assertIn("стр. 1", defs[0])
        self.assertNotIn("def incomplete", defs[0])
        _, fixed = self.index("def fixed(): pass\n")
        self.assertEqual(fixed, ["`def fixed():` (стр. 1)"])

    def test_route_count_and_locations_match_the_app(self):
        # Также проверяем реальный код, не импортируя приложение и настройки.
        root = Path(__file__).resolve().parents[2]
        checked = 0
        with patch.object(project_map, "ROOT", root):
            for file in (root / "backend/app").rglob("*.py"):
                source = file.read_text(encoding="utf-8-sig")
                nodes = [node for node in ast.walk(ast.parse(source))
                         if isinstance(node, (ast.AsyncFunctionDef, ast.FunctionDef))]
                routes, defs = project_map.extract_python(file.relative_to(root))
                locations = [
                    (node.name, node.lineno, d.lineno)
                    for node in nodes for d in node.decorator_list
                    if isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)
                    and isinstance(d.func.value, ast.Name) and d.func.value.id in {"app", "router"}
                    and d.func.attr in {"delete", "get", "post", "put", "patch", "api_route", "websocket"}
                ]
                self.assertEqual(len(routes), len(locations), file)
                for name, line, decorator in locations:
                    self.assertTrue(any(f"-> `{name}` (декоратор: стр. {decorator})" in route for route in routes))
                    self.assertTrue(any(f"def {name}(" in sig and f"(стр. {line})" in sig for sig in defs))
                checked += len(locations)
        self.assertGreater(checked, 0)
