"""Pruebas unitarias y de integración para los 8 perfiles de IDE/agente."""

from __future__ import annotations

import json
import tempfile
import tomllib
import unittest
from pathlib import Path

from sdd_scaffolder import (
    IDE_ORDER,
    ScaffoldConfig,
    ValidationError,
    create_sdd_project,
    parse_ide_selection,
)


class TestIdeProfiles(unittest.TestCase):
    def test_parse_ide_selection_numbers_names_and_all(self) -> None:
        self.assertEqual(parse_ide_selection(""), ("opencode",))
        self.assertEqual(parse_ide_selection("2"), ("antigravity",))
        self.assertEqual(parse_ide_selection("1, 2, 7, 2"), ("opencode", "antigravity", "codex"))
        self.assertEqual(parse_ide_selection("grok,claude-code"), ("grok", "claude-code"))
        self.assertEqual(parse_ide_selection("all"), IDE_ORDER)

    def test_parse_ide_selection_rejects_invalid(self) -> None:
        for invalid in ("0", "9", "vim", "1,desconocido"):
            with self.assertRaises(ValueError):
                parse_ide_selection(invalid)

    def test_antigravity_scaffolding(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = create_sdd_project(
                ScaffoldConfig(
                    project_name="agy-app",
                    base_dir=Path(tmp),
                    ides=("antigravity",),
                )
            )
            root = result.project_root
            self.assertTrue((root / "GEMINI.md").is_file())
            self.assertTrue((root / ".agents" / "rules" / "sdd.md").is_file())
            self.assertTrue((root / ".agents" / "skills" / "sdd-workflow" / "SKILL.md").is_file())
            self.assertTrue((root / "docs" / "constitution.md").is_file())
            self.assertFalse((root / "opencode.json").exists())
            self.assertFalse((root / ".opencode").exists())

    def test_github_spec_kit_solo_uses_specify_constitution(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = create_sdd_project(
                ScaffoldConfig(
                    project_name="sk-app",
                    base_dir=Path(tmp),
                    ides=("spec-kit",),
                )
            )
            root = result.project_root
            self.assertTrue((root / ".specify" / "memory" / "constitution.md").is_file())
            self.assertTrue((root / ".specify" / "templates" / "spec-template.md").is_file())
            self.assertTrue((root / ".specify" / "scripts" / ".gitkeep").is_file())
            self.assertTrue(
                (root / ".github" / "prompts" / "speckit.specify.prompt.md").is_file()
            )
            self.assertFalse((root / "docs").exists())
            self.assertIn(
                ".specify/memory/constitution.md",
                (root / "AGENTS.md").read_text(encoding="utf-8"),
            )

    def test_claude_code_cursor_and_vscode_copilot_configs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            claude_root = create_sdd_project(
                ScaffoldConfig(
                    project_name="claude-app",
                    base_dir=tmp_path,
                    ides=("claude-code",),
                )
            ).project_root
            self.assertTrue((claude_root / "CLAUDE.md").is_file())
            self.assertTrue((claude_root / ".claude" / "commands" / "spec.md").is_file())
            self.assertTrue((claude_root / ".claude" / "skills" / "sdd-workflow" / "SKILL.md").is_file())
            claude_mcp = json.loads((claude_root / ".mcp.json").read_text(encoding="utf-8"))
            self.assertIn("mcpServers", claude_mcp)

            cursor_root = create_sdd_project(
                ScaffoldConfig(
                    project_name="cursor-app",
                    base_dir=tmp_path,
                    ides=("cursor",),
                )
            ).project_root
            self.assertTrue((cursor_root / ".cursor" / "rules" / "sdd.mdc").is_file())
            cursor_mcp = json.loads((cursor_root / ".cursor" / "mcp.json").read_text(encoding="utf-8"))
            self.assertIn("mcpServers", cursor_mcp)

            vscode_root = create_sdd_project(
                ScaffoldConfig(
                    project_name="vscode-app",
                    base_dir=tmp_path,
                    ides=("vscode-copilot",),
                )
            ).project_root
            self.assertTrue((vscode_root / ".github" / "copilot-instructions.md").is_file())
            self.assertTrue((vscode_root / ".github" / "prompts" / "plan.prompt.md").is_file())
            vscode_mcp = json.loads((vscode_root / ".vscode" / "mcp.json").read_text(encoding="utf-8"))
            self.assertIn("servers", vscode_mcp)

    def test_codex_and_grok_generate_valid_toml_and_skills(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            codex_root = create_sdd_project(
                ScaffoldConfig(
                    project_name="codex-app",
                    base_dir=tmp_path,
                    ides=("codex",),
                )
            ).project_root
            codex_toml = tomllib.loads(
                (codex_root / ".codex" / "config.toml").read_text(encoding="utf-8")
            )
            self.assertEqual(codex_toml["approval_policy"], "on-request")
            self.assertTrue((codex_root / ".agents" / "skills" / "sdd-workflow" / "SKILL.md").is_file())

            grok_root = create_sdd_project(
                ScaffoldConfig(
                    project_name="grok-app",
                    base_dir=tmp_path,
                    ides=("grok",),
                )
            ).project_root
            self.assertTrue((grok_root / "GROK.md").is_file())
            self.assertTrue((grok_root / ".grok" / "rules" / "sdd.md").is_file())
            self.assertTrue((grok_root / ".grok" / "skills" / "sdd-workflow" / "SKILL.md").is_file())
            grok_toml = tomllib.loads(
                (grok_root / ".grok" / "config.toml").read_text(encoding="utf-8")
            )
            self.assertEqual(grok_toml["project"]["name"], "grok-app")

    def test_multi_ide_all_generates_cleanly_without_collisions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = create_sdd_project(
                ScaffoldConfig(
                    project_name="full-suite",
                    base_dir=Path(tmp),
                    ides=IDE_ORDER,
                )
            )
            root = result.project_root
            self.assertTrue((root / "opencode.json").is_file())
            self.assertTrue((root / "GEMINI.md").is_file())
            self.assertTrue((root / "CLAUDE.md").is_file())
            self.assertTrue((root / "GROK.md").is_file())
            self.assertTrue((root / "docs" / "constitution.md").is_file())
            self.assertTrue((root / ".specify" / "memory" / "constitution.md").is_file())
            self.assertTrue((root / ".codex" / "config.toml").is_file())
            self.assertTrue((root / ".cursor" / "rules" / "sdd.mdc").is_file())
            self.assertTrue((root / ".vscode" / "mcp.json").is_file())

    def test_invalid_ide_raises_validation_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValidationError):
                create_sdd_project(
                    ScaffoldConfig(
                        project_name="demo",
                        base_dir=Path(tmp),
                        ides=("no-existe",),
                    )
                )


if __name__ == "__main__":
    unittest.main()
