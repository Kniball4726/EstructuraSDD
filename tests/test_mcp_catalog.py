"""Pruebas para el catálogo de servidores MCP y su renderizado nativo por IDE."""

from __future__ import annotations

import json
import tempfile
import tomllib
import unittest
from dataclasses import MISSING, fields
from pathlib import Path

from sdd_scaffolder import (
    MCP_ORDER,
    McpServerDef,
    ScaffoldConfig,
    ValidationError,
    create_sdd_project,
    parse_mcp_selection,
)


class TestMcpCatalog(unittest.TestCase):
    def test_parse_mcp_selection_supports_empty_none_numbers_names_and_all(self) -> None:
        self.assertEqual(parse_mcp_selection(""), ())
        self.assertEqual(parse_mcp_selection("none"), ())
        self.assertEqual(parse_mcp_selection("0"), ())
        self.assertEqual(parse_mcp_selection("1, 3, 1"), ("filesystem", "context7"))
        self.assertEqual(parse_mcp_selection("github,postgres"), ("github", "postgres"))
        self.assertEqual(parse_mcp_selection("all"), MCP_ORDER)

    def test_parse_mcp_selection_rejects_invalid(self) -> None:
        for invalid in ("99", "redis", "1,desconocido"):
            with self.assertRaises(ValueError):
                parse_mcp_selection(invalid)

    def test_selected_mcps_rendered_natively_across_all_supported_ides(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = create_sdd_project(
                ScaffoldConfig(
                    project_name="mcp-multi",
                    base_dir=Path(tmp),
                    ides=("opencode", "claude-code", "cursor", "vscode-copilot", "grok"),
                    mcps=("filesystem", "github", "context7"),
                )
            )
            root = result.project_root

            opencode = json.loads((root / "opencode.json").read_text(encoding="utf-8"))
            self.assertEqual(set(opencode["mcp"].keys()), {"filesystem", "github", "context7"})
            self.assertTrue(opencode["mcp"]["context7"]["enabled"])
            self.assertIn("GITHUB_PERSONAL_ACCESS_TOKEN", opencode["mcp"]["github"]["environment"])

            claude = json.loads((root / ".mcp.json").read_text(encoding="utf-8"))
            self.assertEqual(set(claude["mcpServers"].keys()), {"filesystem", "github", "context7"})
            self.assertIn("env", claude["mcpServers"]["github"])

            cursor = json.loads((root / ".cursor" / "mcp.json").read_text(encoding="utf-8"))
            self.assertEqual(cursor, claude)

            vscode = json.loads((root / ".vscode" / "mcp.json").read_text(encoding="utf-8"))
            self.assertEqual(set(vscode["servers"].keys()), {"filesystem", "github", "context7"})
            self.assertEqual(vscode["servers"]["filesystem"]["type"], "stdio")

            grok_toml = tomllib.loads((root / ".grok" / "config.toml").read_text(encoding="utf-8"))
            self.assertEqual(
                set(grok_toml["mcp"]["servers"].keys()),
                {"filesystem", "github", "context7"},
            )
            self.assertIn("GITHUB_PERSONAL_ACCESS_TOKEN", grok_toml["mcp"]["servers"]["github"]["env"])

    def test_mcp_server_def_uses_default_factory_for_py311_compatibility(self) -> None:
        env_field = next(f for f in fields(McpServerDef) if f.name == "env")
        self.assertIs(env_field.default, MISSING)
        self.assertIsNot(env_field.default_factory, MISSING)

        server = McpServerDef(
            key="demo",
            display_name="Demo",
            description="Demo MCP",
            command="npx",
            args=("-y", "demo-mcp"),
        )
        self.assertEqual(dict(server.env), {})

    def test_invalid_mcp_in_config_raises_validation_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValidationError):
                create_sdd_project(
                    ScaffoldConfig(
                        project_name="bad-mcp",
                        base_dir=Path(tmp),
                        mcps=("inexistente",),
                    )
                )


if __name__ == "__main__":
    unittest.main()
