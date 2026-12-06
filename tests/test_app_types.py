"""Pruebas para perfiles ortogonales de tipo de desarrollo (`--type`)."""

from __future__ import annotations

import io
import tempfile
import unittest
from pathlib import Path

from sdd_scaffolder import (
    APP_TYPE_ORDER,
    APP_TYPES,
    ScaffoldConfig,
    ValidationError,
    audit_sdd_project,
    create_sdd_project,
    parse_app_type_selection,
)
from sdd_scaffolder.cli import main


class TestAppTypes(unittest.TestCase):
    def test_parse_app_type_selection_and_typo_suggestion(self) -> None:
        self.assertEqual(parse_app_type_selection(""), "general")
        for idx, key in enumerate(APP_TYPE_ORDER, start=1):
            self.assertEqual(parse_app_type_selection(str(idx)), key)
            self.assertEqual(parse_app_type_selection(key), key)

        with self.assertRaises(ValueError) as ctx:
            parse_app_type_selection("microservce")
        self.assertIn("¿Quisiste decir 'microservice'?", str(ctx.exception))

    def test_all_app_types_customize_sdd_documents_and_stay_healthy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for key in APP_TYPE_ORDER:
                profile = APP_TYPES[key]
                root = create_sdd_project(
                    ScaffoldConfig(
                        project_name=f"proj-{key}",
                        base_dir=Path(tmp),
                        app_type=key,
                        preset="generic",
                    )
                ).project_root

                constitution = (root / "docs" / "constitution.md").read_text(encoding="utf-8")
                spec_md = (root / "specs" / "001" / "spec.md").read_text(encoding="utf-8")
                plan_md = (root / "specs" / "001" / "plan.md").read_text(encoding="utf-8")
                tasks_md = (root / "specs" / "001" / "tasks.md").read_text(encoding="utf-8")

                self.assertIn(profile.display_name, constitution)
                self.assertIn(profile.architecture_focus, constitution)
                self.assertIn(profile.nfr_focus, spec_md)
                self.assertIn(profile.plan_layers, plan_md)
                self.assertIn(profile.verification_focus, tasks_md)
                self.assertTrue(audit_sdd_project(root).is_healthy)

    def test_invalid_app_type_raises_validation_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValidationError):
                create_sdd_project(
                    ScaffoldConfig(
                        project_name="bad-type",
                        base_dir=Path(tmp),
                        app_type="blockchain-quantum",
                    )
                )

    def test_cli_type_flag_on_init_add_spec_and_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_init = io.StringIO()
            err_init = io.StringIO()
            code = main(
                argv=[
                    "svc-pagos",
                    "--output",
                    tmp,
                    "--ide",
                    "opencode",
                    "--type",
                    "microservice",
                    "--preset",
                    "go",
                ],
                out_stream=out_init,
                err_stream=err_init,
            )
            self.assertEqual(code, 0)
            self.assertIn("Tipo de desarrollo: Microservicio", out_init.getvalue())
            project_dir = Path(tmp) / "svc-pagos"
            self.assertTrue((project_dir / "go.mod").is_file())
            self.assertIn(
                "Bounded context autónomo",
                (project_dir / "docs" / "constitution.md").read_text(encoding="utf-8"),
            )

            self.assertEqual(
                main(
                    argv=["add-spec", str(project_dir), "--title", "Webhooks", "--type", "api"],
                    out_stream=io.StringIO(),
                    err_stream=io.StringIO(),
                ),
                0,
            )
            spec_002 = (project_dir / "specs" / "002" / "spec.md").read_text(encoding="utf-8")
            self.assertIn("API (REST / GraphQL / RPC)", spec_002)

            out_list = io.StringIO()
            self.assertEqual(main(argv=["list"], out_stream=out_list, err_stream=io.StringIO()), 0)
            self.assertIn("Tipos de desarrollo (--type):", out_list.getvalue())
            self.assertIn("microservice", out_list.getvalue())


if __name__ == "__main__":
    unittest.main()
