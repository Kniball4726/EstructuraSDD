"""Pruebas para la interfaz CLI y el formateador de árbol."""

from __future__ import annotations

import io
import tempfile
import unittest
from pathlib import Path

from sdd_scaffolder import __version__
from sdd_scaffolder.cli import main
from sdd_scaffolder.tree_formatter import format_directory_tree


class TestCli(unittest.TestCase):
    def test_interactive_prompt_reprompts_on_invalid_input(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            answers = iter(["", "bad/name", "proyecto-real", "99", "2,7", "", ""])
            out = io.StringIO()
            err = io.StringIO()

            exit_code = main(
                argv=["--output", tmp],
                input_fn=lambda _prompt: next(answers),
                out_stream=out,
                err_stream=err,
            )

            self.assertEqual(exit_code, 0)
            root = Path(tmp) / "proyecto-real"
            self.assertTrue((root / "specs" / "001" / "spec.md").is_file())
            self.assertTrue((root / "GEMINI.md").is_file())
            self.assertTrue((root / ".codex" / "config.toml").is_file())
            self.assertFalse((root / "opencode.json").exists())
            self.assertIn("Antigravity, ChatGPT / Codex", out.getvalue())
            self.assertIn("proyecto-real/", out.getvalue())
            self.assertIn("Error:", err.getvalue())

    def test_cli_ide_flag_supports_multi_selection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = io.StringIO()
            err = io.StringIO()

            exit_code = main(
                argv=["mi-grok-app", "--output", tmp, "--ide", "grok,cursor"],
                out_stream=out,
                err_stream=err,
            )

            self.assertEqual(exit_code, 0)
            self.assertEqual(err.getvalue(), "")
            root = Path(tmp) / "mi-grok-app"
            self.assertTrue((root / "GROK.md").is_file())
            self.assertTrue((root / ".cursor" / "rules" / "sdd.mdc").is_file())
            self.assertIn("Grok, Cursor", out.getvalue())

    def test_non_interactive_positional_argument(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = io.StringIO()
            err = io.StringIO()

            exit_code = main(
                argv=["mi-cli-app", "--output", tmp, "--src-dir", "core"],
                out_stream=out,
                err_stream=err,
            )

            self.assertEqual(exit_code, 0)
            self.assertEqual(err.getvalue(), "")
            self.assertTrue((Path(tmp) / "mi-cli-app" / "core").is_dir())

    def test_keyboard_interrupt_returns_130(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = io.StringIO()
            err = io.StringIO()

            def _interrupt(_prompt: str) -> str:
                raise KeyboardInterrupt

            exit_code = main(
                argv=["--output", tmp],
                input_fn=_interrupt,
                out_stream=out,
                err_stream=err,
            )

            self.assertEqual(exit_code, 130)
            self.assertIn("cancelada", err.getvalue().lower())

    def test_tree_formatter_ascii_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "demo"
            (root / "docs").mkdir(parents=True)
            (root / "docs" / "constitution.md").write_text("# test", encoding="utf-8")
            (root / ".git" / "objects").mkdir(parents=True)

            rendered = format_directory_tree(root, encoding="ascii")
            self.assertIn("demo/", rendered)
            self.assertIn("|-- .git/", rendered)
            self.assertNotIn("objects/", rendered)
            self.assertIn("\\-- docs/", rendered)
            self.assertIn("    \\-- constitution.md", rendered)

    def test_cli_add_spec_subcommand(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_init = io.StringIO()
            err_init = io.StringIO()
            self.assertEqual(
                main(
                    argv=["mi-app", "--output", tmp, "--preset", "python"],
                    out_stream=out_init,
                    err_stream=err_init,
                ),
                0,
            )

            project_dir = str(Path(tmp) / "mi-app")
            out_spec = io.StringIO()
            err_spec = io.StringIO()
            exit_code = main(
                argv=["add-spec", project_dir, "--title", "Login OAuth"],
                out_stream=out_spec,
                err_stream=err_spec,
            )

            self.assertEqual(exit_code, 0)
            self.assertEqual(err_spec.getvalue(), "")
            self.assertIn("002", out_spec.getvalue())
            spec_file = Path(tmp) / "mi-app" / "specs" / "002" / "spec.md"
            self.assertTrue(spec_file.is_file())
            self.assertIn("Login OAuth", spec_file.read_text(encoding="utf-8"))

    def test_cli_git_flag_initializes_repository(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = io.StringIO()
            err = io.StringIO()
            exit_code = main(
                argv=["mi-repo", "--output", tmp, "--git"],
                out_stream=out,
                err_stream=err,
            )

            self.assertEqual(exit_code, 0)
            self.assertTrue((Path(tmp) / "mi-repo" / ".git").is_dir())
            self.assertIn("Git inicializado", out.getvalue())

    def test_interactive_mcp_prompt_when_ide_supports_mcp(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            answers = iter(["mi-mcp-app", "1", "99", "1,3", "2", "n"])
            out = io.StringIO()
            err = io.StringIO()

            exit_code = main(
                argv=["--output", tmp],
                input_fn=lambda _prompt: next(answers),
                out_stream=out,
                err_stream=err,
            )

            self.assertEqual(exit_code, 0)
            self.assertIn("Error:", err.getvalue())
            self.assertIn("Filesystem, Context7", out.getvalue())
            opencode_text = (Path(tmp) / "mi-mcp-app" / "opencode.json").read_text(
                encoding="utf-8"
            )
            self.assertIn('"context7"', opencode_text)

    def test_cli_mcp_flag_and_doctor_subcommand(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_init = io.StringIO()
            err_init = io.StringIO()
            self.assertEqual(
                main(
                    argv=[
                        "app-cli-mcp",
                        "--output",
                        tmp,
                        "--ide",
                        "claude-code",
                        "--mcp",
                        "filesystem,github",
                    ],
                    out_stream=out_init,
                    err_stream=err_init,
                ),
                0,
            )
            self.assertIn("Filesystem, GitHub", out_init.getvalue())

            out_doc = io.StringIO()
            err_doc = io.StringIO()
            self.assertEqual(
                main(
                    argv=["doctor", str(Path(tmp) / "app-cli-mcp")],
                    out_stream=out_doc,
                    err_stream=err_doc,
                ),
                0,
            )
            self.assertIn("OK (saludable)", out_doc.getvalue())

    def test_cli_version_flag(self) -> None:
        out = io.StringIO()
        err = io.StringIO()
        code = main(argv=["--version"], out_stream=out, err_stream=err)
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue().strip(), f"sdd-init {__version__}")

    def test_cli_add_ide_and_add_mcp_subcommands(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project_dir = Path(tmp) / "app-ext"
            self.assertEqual(
                main(
                    argv=["app-ext", "--output", tmp, "--ide", "opencode"],
                    out_stream=io.StringIO(),
                    err_stream=io.StringIO(),
                ),
                0,
            )

            out_ide = io.StringIO()
            err_ide = io.StringIO()
            self.assertEqual(
                main(
                    argv=["add-ide", str(project_dir), "--ide", "cursor,grok"],
                    out_stream=out_ide,
                    err_stream=err_ide,
                ),
                0,
            )
            self.assertIn("Cursor, Grok", out_ide.getvalue())
            self.assertTrue((project_dir / ".cursor" / "rules" / "sdd.mdc").is_file())
            self.assertTrue((project_dir / "GROK.md").is_file())

            out_mcp = io.StringIO()
            err_mcp = io.StringIO()
            self.assertEqual(
                main(
                    argv=["add-mcp", str(project_dir), "--mcp", "filesystem,context7"],
                    out_stream=out_mcp,
                    err_stream=err_mcp,
                ),
                0,
            )
            self.assertIn("Filesystem, Context7", out_mcp.getvalue())
            self.assertIn("opencode.json", out_mcp.getvalue())
            self.assertIn(".cursor/mcp.json", out_mcp.getvalue())
            self.assertIn(".grok/config.toml", out_mcp.getvalue())


if __name__ == "__main__":
    unittest.main()
