"""Pruebas de experiencia de usuario CLI (`list`, `--dry-run`, `--json`, color y sugerencias)."""

from __future__ import annotations

import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sdd_scaffolder import __version__
from sdd_scaffolder.cli import main
from sdd_scaffolder.cli_banner import render_welcome_banner
from sdd_scaffolder.cli_style import CliStyler, resolve_color_enabled
from sdd_scaffolder.user_prefs import USER_CONFIG_ENV_VAR
from sdd_scaffolder.validators import ValidationError, validate_output_dir


class _FakeTty(io.StringIO):
    def isatty(self) -> bool:
        return True


class TestCliUx(unittest.TestCase):
    def test_list_subcommand_displays_ides_presets_and_mcps(self) -> None:
        out = io.StringIO()
        err = io.StringIO()

        code = main(argv=["list"], out_stream=out, err_stream=err)

        self.assertEqual(code, 0)
        self.assertEqual(err.getvalue(), "")
        output = out.getvalue()
        self.assertIn("opencode", output)
        self.assertIn("antigravity", output)
        self.assertIn("python", output)
        self.assertIn("context7", output)

    def test_dry_run_on_init_add_ide_and_add_mcp_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_init = io.StringIO()
            err_init = io.StringIO()
            code_init = main(
                argv=["preview-app", "--output", tmp, "--ide", "opencode,cursor", "--dry-run"],
                out_stream=out_init,
                err_stream=err_init,
            )
            self.assertEqual(code_init, 0)
            self.assertIn("[DRY-RUN]", out_init.getvalue())
            self.assertIn("opencode.json", out_init.getvalue())
            self.assertFalse((Path(tmp) / "preview-app").exists())

            # Creamos un proyecto real para probar add-ide --dry-run y add-mcp --dry-run
            self.assertEqual(
                main(
                    argv=["real-app", "--output", tmp, "--ide", "opencode"],
                    out_stream=io.StringIO(),
                    err_stream=io.StringIO(),
                ),
                0,
            )
            project_dir = Path(tmp) / "real-app"

            out_ide = io.StringIO()
            self.assertEqual(
                main(
                    argv=["add-ide", str(project_dir), "--ide", "cursor", "--dry-run"],
                    out_stream=out_ide,
                    err_stream=io.StringIO(),
                ),
                0,
            )
            self.assertIn("[DRY-RUN]", out_ide.getvalue())
            self.assertIn(".cursor/rules/sdd.mdc", out_ide.getvalue())
            self.assertFalse((project_dir / ".cursor").exists())

            before_opencode = (project_dir / "opencode.json").read_text(encoding="utf-8")
            out_mcp = io.StringIO()
            self.assertEqual(
                main(
                    argv=["add-mcp", str(project_dir), "--mcp", "github", "--dry-run"],
                    out_stream=out_mcp,
                    err_stream=io.StringIO(),
                ),
                0,
            )
            self.assertIn("[DRY-RUN]", out_mcp.getvalue())
            self.assertIn("opencode.json", out_mcp.getvalue())
            self.assertEqual(
                (project_dir / "opencode.json").read_text(encoding="utf-8"),
                before_opencode,
            )

    def test_status_and_doctor_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                main(
                    argv=["json-app", "--output", tmp, "--ide", "opencode,antigravity"],
                    out_stream=io.StringIO(),
                    err_stream=io.StringIO(),
                ),
                0,
            )
            project_dir = Path(tmp) / "json-app"

            out_ok = io.StringIO()
            code_ok = main(
                argv=["doctor", str(project_dir), "--json"],
                out_stream=out_ok,
                err_stream=io.StringIO(),
            )
            self.assertEqual(code_ok, 0)
            payload = json.loads(out_ok.getvalue())
            self.assertTrue(payload["is_healthy"])
            self.assertEqual(payload["project_name"], "json-app")
            self.assertIn("antigravity", payload["detected_ides"])
            self.assertEqual(len(payload["specs"]), 1)

            (project_dir / "MEMORY.md").unlink()
            out_bad = io.StringIO()
            code_bad = main(
                argv=["doctor", str(project_dir), "--json"],
                out_stream=out_bad,
                err_stream=io.StringIO(),
            )
            self.assertEqual(code_bad, 1)
            bad_payload = json.loads(out_bad.getvalue())
            self.assertFalse(bad_payload["is_healthy"])
            self.assertIn("MEMORY.md", bad_payload["missing_items"])

    def test_typo_suggestions_for_ide_mcp_preset_and_subcommand(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            err_ide = io.StringIO()
            self.assertEqual(
                main(
                    argv=["demo", "--output", tmp, "--ide", "opncode"],
                    out_stream=io.StringIO(),
                    err_stream=err_ide,
                ),
                1,
            )
            self.assertIn("¿Quisiste decir 'opencode'?", err_ide.getvalue())

            err_mcp = io.StringIO()
            self.assertEqual(
                main(
                    argv=["demo", "--output", tmp, "--mcp", "githb"],
                    out_stream=io.StringIO(),
                    err_stream=err_mcp,
                ),
                1,
            )
            self.assertIn("¿Quisiste decir 'github'?", err_mcp.getvalue())

            err_preset = io.StringIO()
            self.assertEqual(
                main(
                    argv=["demo", "--output", tmp, "--preset", "pyton"],
                    out_stream=io.StringIO(),
                    err_stream=err_preset,
                ),
                1,
            )
            self.assertIn("¿Quisiste decir 'python'?", err_preset.getvalue())

            err_sub = io.StringIO()
            self.assertEqual(
                main(
                    argv=["add-specs", str(tmp)],
                    out_stream=io.StringIO(),
                    err_stream=err_sub,
                ),
                2,
            )
            self.assertIn("¿Quisiste decir 'add-spec'?", err_sub.getvalue())

    def test_interactive_preset_and_next_steps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            # nombre, IDE (2=antigravity, sin MCP), tipo (2=api), preset inválido + 2(python)
            answers = iter(["guided-app", "2", "2", "99", "2"])
            out = io.StringIO()
            err = io.StringIO()

            code = main(
                argv=["--output", tmp],
                input_fn=lambda _prompt: next(answers),
                out_stream=out,
                err_stream=err,
            )

            self.assertEqual(code, 0)
            root = Path(tmp) / "guided-app"
            self.assertFalse((root / ".git").exists())
            constitution = (root / "docs" / "constitution.md").read_text(encoding="utf-8")
            self.assertIn("Python 3.11+", constitution)
            self.assertIn("API (REST / GraphQL / RPC)", constitution)
            self.assertIn("Próximos pasos:", out.getvalue())
            self.assertIn("cd guided-app", out.getvalue())
            self.assertIn("Error:", err.getvalue())

    def test_ansi_styler_respects_tty_and_no_color(self) -> None:
        tty = _FakeTty()
        plain = io.StringIO()

        self.assertFalse(resolve_color_enabled(plain))
        with patch.dict(os.environ, {"NO_COLOR": "", "TERM": "xterm-256color"}, clear=False):
            self.assertTrue(resolve_color_enabled(tty))
            self.assertFalse(resolve_color_enabled(tty, no_color=True))
        with patch.dict(os.environ, {"NO_COLOR": "1", "TERM": "xterm-256color"}, clear=False):
            self.assertFalse(resolve_color_enabled(tty))
        with patch.dict(os.environ, {"NO_COLOR": "", "TERM": "dumb"}, clear=False):
            self.assertFalse(resolve_color_enabled(tty))

        styled = CliStyler(enabled=True).success("OK")
        self.assertIn("\033[32m", styled)
        self.assertEqual(CliStyler(enabled=False).success("OK"), "OK")

    def test_welcome_banner_unicode_ascii_compact_and_no_banner_flag(self) -> None:
        unicode_banner = render_welcome_banner("1.2.0", encoding="utf-8", width=80)
        self.assertIn("╭", unicode_banner)
        self.assertIn("█▀▀ █▀▄ █▀▄", unicode_banner)
        self.assertIn("sdd-init  v1.2.0", unicode_banner)
        self.assertEqual(len({len(line) for line in unicode_banner.splitlines()}), 1)

        ascii_banner = render_welcome_banner("1.2.0", encoding="cp1252", width=80)
        ascii_banner.encode("ascii")
        self.assertIn("+--", ascii_banner)
        self.assertIn("sdd-init  v1.2.0", ascii_banner)
        self.assertEqual(len({len(line) for line in ascii_banner.splitlines()}), 1)

        compact_banner = render_welcome_banner("1.2.0", encoding="utf-8", width=40)
        self.assertNotIn("╭", compact_banner)
        self.assertIn("sdd-init v1.2.0", compact_banner)

        out_with = io.StringIO()
        self.assertEqual(main(argv=["list"], out_stream=out_with, err_stream=io.StringIO()), 0)
        self.assertIn(f"v{__version__}", out_with.getvalue())

        out_without = io.StringIO()
        self.assertEqual(
            main(argv=["list", "--no-banner"], out_stream=out_without, err_stream=io.StringIO()),
            0,
        )
        self.assertNotIn("Spec-Driven Development CLI", out_without.getvalue())

    def test_interactive_init_pauses_for_enter_at_end_while_non_interactive_does_not(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            seen_prompts: list[str] = []
            answers = iter(["pause-app", "2", "1", "1", ""])

            def _capture_input(prompt: str) -> str:
                seen_prompts.append(prompt)
                return next(answers)

            code = main(
                argv=["--output", tmp],
                input_fn=_capture_input,
                out_stream=io.StringIO(),
                err_stream=io.StringIO(),
            )
            self.assertEqual(code, 0)
            self.assertTrue(any("Presiona Enter para salir" in p for p in seen_prompts))

            non_interactive_prompts: list[str] = []
            code_direct = main(
                argv=["direct-app", "--output", tmp],
                input_fn=lambda p: (non_interactive_prompts.append(p), "")[1],
                out_stream=io.StringIO(),
                err_stream=io.StringIO(),
            )
            self.assertEqual(code_direct, 0)
            self.assertEqual(non_interactive_prompts, [])

    def test_interactive_output_dir_prompt_supports_quoted_paths_reprompt_and_enter_default(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cfg_file = tmp_path / "no-prefs.toml"
            existing_file = tmp_path / "archivo.txt"
            existing_file.write_text("bloquea", encoding="utf-8")
            custom_dest = tmp_path / "mis proyectos"
            default_cwd = tmp_path / "cwd-default"
            default_cwd.mkdir()

            with patch.dict(os.environ, {USER_CONFIG_ENV_VAR: str(cfg_file)}, clear=False):
                # Caso 1: ruta inválida (archivo existente) -> reprompt -> ruta entrecomillada
                answers = iter(["quoted-app", str(existing_file), f'"{custom_dest}"', "2", "1", "1", ""])
                err = io.StringIO()
                code = main(
                    argv=[],
                    input_fn=lambda _p: next(answers),
                    out_stream=io.StringIO(),
                    err_stream=err,
                )
                self.assertEqual(code, 0)
                self.assertIn("apunta a un archivo existente", err.getvalue())
                self.assertTrue((custom_dest / "quoted-app" / "GEMINI.md").is_file())

                # Caso 2: pulsar Enter usa Path.cwd() cuando no hay preferencia guardada
                seen_prompts: list[str] = []
                answers_default = iter(["cwd-app", "", "2", "1", "1", ""])

                def _capture(prompt: str) -> str:
                    seen_prompts.append(prompt)
                    return next(answers_default)

                with patch("pathlib.Path.cwd", return_value=default_cwd):
                    code_default = main(
                        argv=[],
                        input_fn=_capture,
                        out_stream=io.StringIO(),
                        err_stream=io.StringIO(),
                    )
                self.assertEqual(code_default, 0)
                self.assertTrue(any(str(default_cwd) in p for p in seen_prompts))
                self.assertTrue((default_cwd / "cwd-app" / "GEMINI.md").is_file())

    def test_validate_output_dir_strips_quotes_expands_home_and_rejects_empty_or_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            target = tmp_path / "con espacios"
            self.assertEqual(validate_output_dir(f'"{target}"'), target)
            self.assertEqual(validate_output_dir(f"'{target}'"), target)
            self.assertEqual(validate_output_dir("~/demo-sdd"), Path.home() / "demo-sdd")

            with self.assertRaises(ValidationError):
                validate_output_dir('""')

            blocker = tmp_path / "file.txt"
            blocker.write_text("x", encoding="utf-8")
            with self.assertRaises(ValidationError):
                validate_output_dir(str(blocker))


if __name__ == "__main__":
    unittest.main()
