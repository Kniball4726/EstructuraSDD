"""Pruebas unitarias e integración para `add-ide`, `add-mcp` y fusión de MCPs."""

from __future__ import annotations

import json
import tempfile
import tomllib
import unittest
from pathlib import Path

from sdd_scaffolder import (
    InvalidProjectError,
    ScaffoldConfig,
    ValidationError,
    add_ides_to_project,
    add_mcps_to_project,
    audit_sdd_project,
    create_sdd_project,
)


class TestExtensions(unittest.TestCase):
    def test_add_ides_adds_new_ide_without_overwriting_existing_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project_root = create_sdd_project(
                ScaffoldConfig(
                    project_name="extend-ide",
                    base_dir=Path(tmp),
                    ides=("opencode",),
                    preset="python",
                )
            ).project_root

            opencode_json = project_root / "opencode.json"
            original_content = opencode_json.read_text(encoding="utf-8")

            result = add_ides_to_project(
                project_root=project_root,
                ides=("antigravity", "cursor", "opencode"),
                mcps=("filesystem",),
            )

            self.assertEqual(result.added_ides, ("antigravity", "cursor", "opencode"))
            self.assertTrue((project_root / "GEMINI.md").is_file())
            self.assertTrue((project_root / ".cursor" / "rules" / "sdd.mdc").is_file())
            self.assertTrue((project_root / ".cursor" / "mcp.json").is_file())
            # El opencode.json previo no se sobrescribe sin overwrite=True
            self.assertEqual(opencode_json.read_text(encoding="utf-8"), original_content)
            self.assertIn(opencode_json.resolve(), result.skipped_files)

            audit = audit_sdd_project(project_root)
            self.assertTrue(audit.is_healthy)
            self.assertIn("antigravity", audit.detected_ides)
            self.assertIn("cursor", audit.detected_ides)

    def test_add_ides_with_overwrite_replaces_existing_ide_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project_root = create_sdd_project(
                ScaffoldConfig(
                    project_name="overwrite-ide",
                    base_dir=Path(tmp),
                    ides=("opencode",),
                )
            ).project_root

            result = add_ides_to_project(
                project_root=project_root,
                ides=("opencode",),
                mcps=("context7",),
                overwrite=True,
            )

            self.assertEqual(result.skipped_files, ())
            opencode = json.loads((project_root / "opencode.json").read_text(encoding="utf-8"))
            self.assertIn("context7", opencode["mcp"])

    def test_add_mcps_merges_natively_and_preserves_custom_servers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project_root = create_sdd_project(
                ScaffoldConfig(
                    project_name="extend-mcp",
                    base_dir=Path(tmp),
                    ides=("opencode", "claude-code", "cursor", "vscode-copilot", "grok"),
                    mcps=("filesystem",),
                )
            ).project_root

            # Agregamos un servidor personalizado a opencode.json para comprobar preservación
            opencode_path = project_root / "opencode.json"
            opencode_data = json.loads(opencode_path.read_text(encoding="utf-8"))
            opencode_data["mcp"]["custom-internal"] = {
                "type": "local",
                "command": ["python", "-m", "my_mcp"],
                "environment": {},
                "enabled": True,
            }
            opencode_path.write_text(json.dumps(opencode_data, indent=2), encoding="utf-8")

            result = add_mcps_to_project(
                project_root=project_root,
                mcps=("github", "context7"),
            )

            self.assertEqual(result.added_mcps, ("github", "context7"))
            self.assertEqual(len(result.updated_files), 5)

            opencode_after = json.loads(opencode_path.read_text(encoding="utf-8"))
            self.assertIn("custom-internal", opencode_after["mcp"])
            self.assertIn("filesystem", opencode_after["mcp"])
            self.assertIn("github", opencode_after["mcp"])
            self.assertIn("context7", opencode_after["mcp"])

            claude_after = json.loads((project_root / ".mcp.json").read_text(encoding="utf-8"))
            self.assertEqual(
                set(claude_after["mcpServers"].keys()),
                {"filesystem", "github", "context7"},
            )

            vscode_after = json.loads(
                (project_root / ".vscode" / "mcp.json").read_text(encoding="utf-8")
            )
            self.assertEqual(
                set(vscode_after["servers"].keys()),
                {"filesystem", "github", "context7"},
            )

            grok_after = tomllib.loads(
                (project_root / ".grok" / "config.toml").read_text(encoding="utf-8")
            )
            self.assertEqual(
                set(grok_after["mcp"]["servers"].keys()),
                {"filesystem", "github", "context7"},
            )

            # Re-ejecutar add_mcps con uno ya existente no duplica tablas TOML
            add_mcps_to_project(project_root=project_root, mcps=("github",))
            grok_reloaded = tomllib.loads(
                (project_root / ".grok" / "config.toml").read_text(encoding="utf-8")
            )
            self.assertIn("github", grok_reloaded["mcp"]["servers"])

    def test_add_mcps_replaces_disabled_example_stub(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project_root = create_sdd_project(
                ScaffoldConfig(
                    project_name="stub-mcp",
                    base_dir=Path(tmp),
                    ides=("opencode", "claude-code"),
                )
            ).project_root

            add_mcps_to_project(project_root=project_root, mcps=("sqlite",))

            opencode = json.loads((project_root / "opencode.json").read_text(encoding="utf-8"))
            self.assertNotIn("filesystem-ejemplo", opencode["mcp"])
            self.assertIn("sqlite", opencode["mcp"])

            claude = json.loads((project_root / ".mcp.json").read_text(encoding="utf-8"))
            self.assertNotIn("filesystem-ejemplo", claude["mcpServers"])
            self.assertIn("sqlite", claude["mcpServers"])

    def test_add_mcps_rejects_empty_selection_or_non_mcp_ide(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project_root = create_sdd_project(
                ScaffoldConfig(
                    project_name="only-antigravity",
                    base_dir=Path(tmp),
                    ides=("antigravity",),
                )
            ).project_root

            with self.assertRaises(ValidationError):
                add_mcps_to_project(project_root=project_root, mcps="none")

            with self.assertRaises(InvalidProjectError):
                add_mcps_to_project(project_root=project_root, mcps="filesystem")

            with self.assertRaises(ValidationError):
                add_mcps_to_project(
                    project_root=project_root,
                    mcps="filesystem",
                    ides="antigravity",
                )

    def test_add_ides_rejects_non_sdd_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(InvalidProjectError):
                add_ides_to_project(project_root=Path(tmp), ides="cursor")


if __name__ == "__main__":
    unittest.main()
