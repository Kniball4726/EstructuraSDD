"""Pruebas para auditoría profunda, `~/.sdd-init.toml`, `remove-mcp`, `sync-mcp` y `completion`."""

from __future__ import annotations

import io
import json
import os
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from sdd_scaffolder import (
    ScaffoldConfig,
    add_mcps_to_project,
    audit_sdd_project,
    create_sdd_project,
    remove_mcps_from_project,
    sync_mcps_across_ides,
)
from sdd_scaffolder.cli import main
from sdd_scaffolder.user_prefs import USER_CONFIG_ENV_VAR


class TestV14Features(unittest.TestCase):
    def test_doctor_detects_corrupt_json_toml_and_empty_tasks_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = create_sdd_project(
                ScaffoldConfig(
                    project_name="deep-audit",
                    base_dir=Path(tmp),
                    ides=("opencode", "grok"),
                )
            ).project_root

            # Proyecto recién creado es saludable pero muestra advertencias de placeholders
            initial = audit_sdd_project(root)
            self.assertTrue(initial.is_healthy)
            self.assertEqual(initial.config_errors, ())
            self.assertTrue(any("placeholder" in w for w in initial.warnings))

            # Vaciar tasks.md dispara advertencia de 0 tareas
            (root / "specs" / "001" / "tasks.md").write_text("# Sin tareas\n", encoding="utf-8")
            with_empty_tasks = audit_sdd_project(root)
            self.assertTrue(any("no contiene checkboxes" in w for w in with_empty_tasks.warnings))

            # Corromper opencode.json y .grok/config.toml vuelve el proyecto no saludable
            (root / "opencode.json").write_text("{json roto", encoding="utf-8")
            (root / ".grok" / "config.toml").write_text("[[[toml roto", encoding="utf-8")

            out = io.StringIO()
            code = main(
                argv=["doctor", str(root), "--json"],
                out_stream=out,
                err_stream=io.StringIO(),
            )
            self.assertEqual(code, 1)
            payload = json.loads(out.getvalue())
            self.assertFalse(payload["is_healthy"])
            self.assertEqual(len(payload["config_errors"]), 2)
            self.assertTrue(any("opencode.json" in err for err in payload["config_errors"]))
            self.assertTrue(any(".grok/config.toml" in err for err in payload["config_errors"]))

    def test_user_preferences_config_command_and_defaults_in_init(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cfg_file = tmp_path / "custom-sdd-init.toml"

            with patch.dict(os.environ, {USER_CONFIG_ENV_VAR: str(cfg_file)}, clear=False):
                # Guardar preferencias
                out_save = io.StringIO()
                code_save = main(
                    argv=[
                        "config",
                        "--ide",
                        "opencode,antigravity",
                        "--mcp",
                        "filesystem,context7",
                        "--type",
                        "api",
                        "--preset",
                        "python",
                        "--src-dir",
                        "app",
                    ],
                    out_stream=out_save,
                    err_stream=io.StringIO(),
                )
                self.assertEqual(code_save, 0)
                self.assertTrue(cfg_file.is_file())
                self.assertIn("Preferencias guardadas", out_save.getvalue())

                # Consultar preferencias
                out_show = io.StringIO()
                self.assertEqual(
                    main(argv=["config"], out_stream=out_show, err_stream=io.StringIO()),
                    0,
                )
                self.assertIn("opencode, antigravity", out_show.getvalue())
                self.assertIn("preset: python", out_show.getvalue())

                # init no interactivo usa las preferencias guardadas sin pasar flags
                self.assertEqual(
                    main(
                        argv=["auto-prefs-app", "--output", str(tmp_path)],
                        out_stream=io.StringIO(),
                        err_stream=io.StringIO(),
                    ),
                    0,
                )
                project_root = tmp_path / "auto-prefs-app"
                self.assertTrue((project_root / "GEMINI.md").is_file())
                self.assertTrue((project_root / "app" / "auto_prefs_app" / "__init__.py").is_file())
                opencode = json.loads((project_root / "opencode.json").read_text(encoding="utf-8"))
                self.assertIn("context7", opencode["mcp"])
                self.assertIn(
                    "API (REST / GraphQL / RPC)",
                    (project_root / "docs" / "constitution.md").read_text(encoding="utf-8"),
                )

                # init interactivo pulsando Enter acepta las preferencias guardadas
                answers = iter(["enter-prefs-app", "", "", "", ""])
                self.assertEqual(
                    main(
                        argv=["--output", str(tmp_path)],
                        input_fn=lambda _p: next(answers),
                        out_stream=io.StringIO(),
                        err_stream=io.StringIO(),
                    ),
                    0,
                )
                self.assertTrue((tmp_path / "enter-prefs-app" / "GEMINI.md").is_file())

                # Reset elimina el archivo
                out_reset = io.StringIO()
                self.assertEqual(
                    main(
                        argv=["config", "--reset"],
                        out_stream=out_reset,
                        err_stream=io.StringIO(),
                    ),
                    0,
                )
                self.assertFalse(cfg_file.exists())

    def test_user_preferences_output_dir_in_interactive_and_non_interactive_init(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cfg_file = tmp_path / "output-prefs.toml"
            saved_dir = (tmp_path / "workspace-proyectos").resolve()
            override_dir = tmp_path / "otro-destino"
            blocker_file = tmp_path / "no-soy-carpeta.txt"
            blocker_file.write_text("x", encoding="utf-8")

            with patch.dict(os.environ, {USER_CONFIG_ENV_VAR: str(cfg_file)}, clear=False):
                # Guardar carpeta destino inválida falla con código 1
                err_bad = io.StringIO()
                self.assertEqual(
                    main(
                        argv=["config", "--output", str(blocker_file)],
                        out_stream=io.StringIO(),
                        err_stream=err_bad,
                    ),
                    1,
                )
                self.assertIn("apunta a un archivo existente", err_bad.getvalue())

                # Guardar carpeta destino válida en ~/.sdd-init.toml
                out_cfg = io.StringIO()
                self.assertEqual(
                    main(
                        argv=["config", "--output", str(saved_dir), "--ide", "antigravity"],
                        out_stream=out_cfg,
                        err_stream=io.StringIO(),
                    ),
                    0,
                )
                self.assertIn(f"output_dir: {saved_dir}", out_cfg.getvalue())

                # init no interactivo sin --output usa la carpeta guardada
                self.assertEqual(
                    main(
                        argv=["direct-saved-app"],
                        out_stream=io.StringIO(),
                        err_stream=io.StringIO(),
                    ),
                    0,
                )
                self.assertTrue((saved_dir / "direct-saved-app" / "GEMINI.md").is_file())

                # init no interactivo con --output explícito sobrescribe la preferencia
                self.assertEqual(
                    main(
                        argv=["override-app", "--output", str(override_dir)],
                        out_stream=io.StringIO(),
                        err_stream=io.StringIO(),
                    ),
                    0,
                )
                self.assertTrue((override_dir / "override-app" / "GEMINI.md").is_file())

                # init interactivo sin --output ofrece la carpeta guardada al pulsar Enter
                seen_prompts: list[str] = []
                answers = iter(["interactive-saved-app", "", "", "", "", ""])

                def _capture(prompt: str) -> str:
                    seen_prompts.append(prompt)
                    return next(answers)

                self.assertEqual(
                    main(
                        argv=[],
                        input_fn=_capture,
                        out_stream=io.StringIO(),
                        err_stream=io.StringIO(),
                    ),
                    0,
                )
                self.assertTrue(any(str(saved_dir) in p for p in seen_prompts))
                self.assertTrue((saved_dir / "interactive-saved-app" / "GEMINI.md").is_file())

    def test_remove_mcp_and_sync_mcp_across_all_supported_ides(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = create_sdd_project(
                ScaffoldConfig(
                    project_name="mcp-ops-app",
                    base_dir=Path(tmp),
                    ides=("opencode", "claude-code", "cursor", "vscode-copilot", "grok"),
                    mcps=("filesystem", "github", "context7"),
                )
            ).project_root

            # Dry-run no elimina nada
            dry = remove_mcps_from_project(root, mcps="github", dry_run=True)
            self.assertEqual(dry.removed_mcps, ("github",))
            self.assertIn(
                "github",
                json.loads((root / "opencode.json").read_text(encoding="utf-8"))["mcp"],
            )

            # remove-mcp real por CLI elimina github en todos los IDEs (incluyendo TOML)
            out_rm = io.StringIO()
            self.assertEqual(
                main(
                    argv=["remove-mcp", str(root), "--mcp", "github"],
                    out_stream=out_rm,
                    err_stream=io.StringIO(),
                ),
                0,
            )
            self.assertNotIn(
                "github",
                json.loads((root / "opencode.json").read_text(encoding="utf-8"))["mcp"],
            )
            grok_after_rm = tomllib.loads(
                (root / ".grok" / "config.toml").read_text(encoding="utf-8")
            )
            self.assertNotIn("github", grok_after_rm["mcp"]["servers"])
            self.assertIn("context7", grok_after_rm["mcp"]["servers"])

            # Desalineamos agregando postgres solo en opencode y sqlite solo en cursor
            add_mcps_to_project(root, mcps="postgres", ides="opencode")
            add_mcps_to_project(root, mcps="sqlite", ides="cursor")

            # sync-mcp alinea todos los IDEs con la unión completa
            sync_result = sync_mcps_across_ides(root)
            self.assertEqual(
                set(sync_result.synced_mcps),
                {"filesystem", "context7", "sqlite", "postgres"},
            )
            vscode = json.loads((root / ".vscode" / "mcp.json").read_text(encoding="utf-8"))
            self.assertEqual(
                set(vscode["servers"].keys()),
                {"filesystem", "context7", "sqlite", "postgres"},
            )
            grok_synced = tomllib.loads(
                (root / ".grok" / "config.toml").read_text(encoding="utf-8")
            )
            self.assertEqual(
                set(grok_synced["mcp"]["servers"].keys()),
                {"filesystem", "context7", "sqlite", "postgres"},
            )

            # CLI sync-mcp --dry-run
            out_sync = io.StringIO()
            self.assertEqual(
                main(
                    argv=["sync-mcp", str(root), "--dry-run"],
                    out_stream=out_sync,
                    err_stream=io.StringIO(),
                ),
                0,
            )
            self.assertIn("[DRY-RUN]", out_sync.getvalue())

    def test_shell_completion_for_bash_zsh_powershell_and_invalid_shell(self) -> None:
        for shell, marker in (
            ("bash", "complete -F _sdd_init_complete sdd-init sdd"),
            ("zsh", "#compdef sdd-init sdd"),
            ("powershell", "Register-ArgumentCompleter"),
        ):
            out = io.StringIO()
            err = io.StringIO()
            code = main(argv=["completion", shell], out_stream=out, err_stream=err)
            self.assertEqual(code, 0)
            self.assertEqual(err.getvalue(), "")
            self.assertIn(marker, out.getvalue())
            self.assertIn("sync-mcp", out.getvalue())

        err_bad = io.StringIO()
        code_bad = main(argv=["completion", "bsh"], out_stream=io.StringIO(), err_stream=err_bad)
        self.assertEqual(code_bad, 1)
        self.assertIn("¿Quisiste decir 'bash'?", err_bad.getvalue())


if __name__ == "__main__":
    unittest.main()
