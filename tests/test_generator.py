"""Pruebas de integración para el plano y generador en disco."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from sdd_scaffolder import (
    ProjectExistsError,
    ScaffoldConfig,
    ValidationError,
    create_sdd_project,
)


class TestGenerator(unittest.TestCase):
    def test_creates_complete_sdd_structure_with_templates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base_dir = Path(tmp)
            config = ScaffoldConfig(
                project_name="demo-sdd",
                base_dir=base_dir,
                created_on=date(2026, 12, 5),
            )

            result = create_sdd_project(config)
            root = base_dir / "demo-sdd"

            self.assertEqual(result.project_root, root)
            self.assertTrue(root.is_dir())

            expected_dirs = [
                root / ".opencode",
                root / ".opencode" / "commands",
                root / ".agents",
                root / ".agents" / "skills",
                root / "docs",
                root / "specs",
                root / "specs" / "001",
                root / "tests",
                root / "src",
            ]
            for directory in expected_dirs:
                self.assertTrue(directory.is_dir(), f"Falta directorio: {directory}")

            expected_md_files = [
                root / "AGENTS.md",
                root / "MEMORY.md",
                root / "docs" / "constitution.md",
                root / "specs" / "001" / "spec.md",
                root / "specs" / "001" / "plan.md",
                root / "specs" / "001" / "tasks.md",
            ]
            for file_path in expected_md_files:
                self.assertTrue(file_path.is_file(), f"Falta archivo: {file_path}")
                content = file_path.read_text(encoding="utf-8")
                self.assertIn("demo-sdd", content)

            opencode_path = root / "opencode.json"
            self.assertTrue(opencode_path.is_file(), "Falta opencode.json")
            opencode_data = json.loads(opencode_path.read_text(encoding="utf-8"))
            self.assertEqual(opencode_data["$schema"], "https://opencode.ai/config.json")
            self.assertIn("mcp", opencode_data)
            self.assertIn("filesystem-ejemplo", opencode_data["mcp"])
            example_mcp = opencode_data["mcp"]["filesystem-ejemplo"]
            self.assertEqual(example_mcp["type"], "local")
            self.assertIsInstance(example_mcp["command"], list)
            self.assertFalse(example_mcp["enabled"])

            for cmd_name in ("spec.md", "plan.md", "tasks.md", "implement.md"):
                cmd_path = root / ".opencode" / "commands" / cmd_name
                self.assertTrue(cmd_path.is_file(), f"Falta comando: {cmd_path}")
                cmd_content = cmd_path.read_text(encoding="utf-8")
                self.assertTrue(cmd_content.startswith("---\n"))
                self.assertIn("$ARGUMENTS", cmd_content)

            self.assertTrue((root / ".gitignore").is_file())
            self.assertTrue((root / ".agents" / "skills" / ".gitkeep").is_file())
            self.assertTrue((root / "src" / ".gitkeep").is_file())
            self.assertTrue((root / "tests" / ".gitkeep").is_file())
            self.assertFalse((root / ".opencode" / "commands" / ".gitkeep").exists())

            self.assertIn("2026-12-05", (root / "MEMORY.md").read_text(encoding="utf-8"))
            self.assertIn("`src/`", (root / "docs" / "constitution.md").read_text(encoding="utf-8"))

    def test_custom_src_dir_is_respected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = ScaffoldConfig(
                project_name="api-pagos",
                base_dir=Path(tmp),
                src_dir="app",
            )
            result = create_sdd_project(config)

            self.assertTrue((result.project_root / "app").is_dir())
            self.assertFalse((result.project_root / "src").exists())
            self.assertIn(
                "`app/`",
                (result.project_root / "AGENTS.md").read_text(encoding="utf-8"),
            )

    def test_raises_when_project_exists_without_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base_dir = Path(tmp)
            (base_dir / "existente").mkdir()

            with self.assertRaises(ProjectExistsError):
                create_sdd_project(
                    ScaffoldConfig(project_name="existente", base_dir=base_dir)
                )

    def test_overwrites_when_flag_enabled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base_dir = Path(tmp)
            config = ScaffoldConfig(
                project_name="existente",
                base_dir=base_dir,
                overwrite=True,
            )
            (base_dir / "existente").mkdir()

            result = create_sdd_project(config)
            self.assertTrue((result.project_root / "AGENTS.md").is_file())

    def test_invalid_project_name_raises_validation_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValidationError):
                create_sdd_project(
                    ScaffoldConfig(project_name="../escape", base_dir=Path(tmp))
                )

    def test_rejects_src_dir_colliding_with_reserved_sdd_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for reserved in ("docs", "specs", "tests", ".agents"):
                with self.assertRaises(ValidationError):
                    create_sdd_project(
                        ScaffoldConfig(
                            project_name="demo",
                            base_dir=Path(tmp),
                            src_dir=reserved,
                        )
                    )

    def test_deduplicates_agent_dirs_and_reflects_them_in_agents_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = create_sdd_project(
                ScaffoldConfig(
                    project_name="demo",
                    base_dir=Path(tmp),
                    agent_dirs=(".agents", ".claude", ".AGENTS"),
                )
            )
            agents_md = (result.project_root / "AGENTS.md").read_text(encoding="utf-8")
            self.assertTrue((result.project_root / ".agents").is_dir())
            self.assertTrue((result.project_root / ".agents" / "skills").is_dir())
            self.assertTrue((result.project_root / ".claude").is_dir())
            self.assertFalse((result.project_root / ".opencode").exists())
            self.assertIn("`.agents/` y `.claude/`", agents_md)

    def test_presets_customize_constitution_and_gitignore(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            py_result = create_sdd_project(
                ScaffoldConfig(
                    project_name="py-app",
                    base_dir=Path(tmp),
                    preset="python",
                )
            )
            self.assertIn(
                "__pycache__/",
                (py_result.project_root / ".gitignore").read_text(encoding="utf-8"),
            )
            self.assertIn(
                "Python 3.11+",
                (py_result.project_root / "docs" / "constitution.md").read_text(
                    encoding="utf-8"
                ),
            )

            node_result = create_sdd_project(
                ScaffoldConfig(
                    project_name="ts-app",
                    base_dir=Path(tmp),
                    preset="node",
                )
            )
            self.assertIn(
                "node_modules/",
                (node_result.project_root / ".gitignore").read_text(encoding="utf-8"),
            )
            self.assertIn(
                "Node.js 20+ / TypeScript",
                (node_result.project_root / "docs" / "constitution.md").read_text(
                    encoding="utf-8"
                ),
            )

    def test_custom_templates_dir_overrides_selected_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            custom_templates = tmp_path / "mis_plantillas"
            custom_templates.mkdir()
            (custom_templates / "AGENTS.md.tmpl").write_text(
                "# PERSONALIZADO $project_name ($src_dir)\n",
                encoding="utf-8",
            )

            result = create_sdd_project(
                ScaffoldConfig(
                    project_name="custom-app",
                    base_dir=tmp_path,
                    src_dir="app",
                    templates_dir=custom_templates,
                )
            )

            self.assertEqual(
                (result.project_root / "AGENTS.md").read_text(encoding="utf-8"),
                "# PERSONALIZADO custom-app (app)\n",
            )
            # Los demás archivos siguen usando las plantillas del paquete
            self.assertIn(
                "custom-app",
                (result.project_root / "MEMORY.md").read_text(encoding="utf-8"),
            )

    def test_invalid_preset_and_templates_dir_raise_validation_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValidationError):
                create_sdd_project(
                    ScaffoldConfig(
                        project_name="demo",
                        base_dir=Path(tmp),
                        preset="cobol",
                    )
                )

            with self.assertRaises(ValidationError):
                create_sdd_project(
                    ScaffoldConfig(
                        project_name="demo",
                        base_dir=Path(tmp),
                        templates_dir=Path(tmp) / "inexistente",
                    )
                )

    def test_init_git_creates_git_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = create_sdd_project(
                ScaffoldConfig(
                    project_name="repo-sdd",
                    base_dir=Path(tmp),
                    init_git=True,
                )
            )
            self.assertTrue(result.git_initialized)
            self.assertTrue((result.project_root / ".git").is_dir())

    def test_pyinstaller_meipass_template_resolution(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            meipass_root = Path(tmp) / "meipass"
            tmpl_dir = meipass_root / "sdd_scaffolder" / "template_files"
            tmpl_dir.mkdir(parents=True)
            (tmpl_dir / "AGENTS.md.tmpl").write_text(
                "# FROZEN $project_name\n",
                encoding="utf-8",
            )

            with mock.patch.object(sys, "_MEIPASS", str(meipass_root), create=True):
                result = create_sdd_project(
                    ScaffoldConfig(
                        project_name="frozen-app",
                        base_dir=Path(tmp),
                    )
                )

            self.assertEqual(
                (result.project_root / "AGENTS.md").read_text(encoding="utf-8"),
                "# FROZEN frozen-app\n",
            )


if __name__ == "__main__":
    unittest.main()
