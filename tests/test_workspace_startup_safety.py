"""Reject editor auto-start and unrelated CLI session imports without executing them."""
import ast
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "roots"


class WorkspaceStartupSafetyTests(unittest.TestCase):
    def test_workspace_does_not_start_tasks(self):
        settings = json.loads((ROOT / ".vscode" / "settings.json").read_text(encoding="utf-8"))
        tasks = json.loads((ROOT / ".vscode" / "tasks.json").read_text(encoding="utf-8"))
        self.assertEqual(settings.get("task.allowAutomaticTasks"), "off")
        self.assertNotIn("tasks", settings)
        self.assertEqual(tasks.get("tasks"), [])

    def test_unrelated_startup_artifacts_are_absent(self):
        for candidate in (".vscode/inq", ".vscode/ini", f"src/{PACKAGE}/utils/session.py"):
            with self.subTest(candidate=candidate):
                self.assertFalse((ROOT / candidate).exists())
        self.assertFalse(list((ROOT / "public" / "fonts").glob("*.lkf")))

    def test_package_does_not_import_unrelated_session_helpers(self):
        names = {"utils.session", "utils.transport",
                 f"{PACKAGE}.utils.session", f"{PACKAGE}.utils.transport"}
        for path in (ROOT / "src" / PACKAGE).rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports = {item.name for item in node.names}
                elif isinstance(node, ast.ImportFrom):
                    imports = {node.module or ""}
                    imports.update(f"{node.module}.{item.name}" for item in node.names)
                else:
                    continue
                with self.subTest(path=path, line=node.lineno):
                    self.assertFalse(names.intersection(imports))


if __name__ == "__main__":
    unittest.main()
