"""Pruebas para el servicio de auditoría (`status` / `doctor`)."""

from __future__ import annotations

import io
import tempfile
import unittest
from pathlib import Path

from sdd_scaffolder import (
    InvalidProjectError,
    ScaffoldConfig,
    add_spec_iteration,
    audit_sdd_project,
    create_sdd_project,
    format_audit_report,
)
from sdd_scaffolder.cli import main


class TestDoctor(unittest.TestCase):
    def test_audit_healthy_project_counts_tasks_and_detects_ides(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = create_sdd_project(
                ScaffoldConfig(
                    project_name="sano",
                    base_dir=Path(tmp),
                    ides=("opencode", "antigravity", "grok"),
                )
            )
            tasks_file = project.project_root / "specs" / "001" / "tasks.md"
            tasks_file.write_text(
                "# Tareas\n- [x] T-01\n- [X] T-02\n- [ ] T-03\n",
                encoding="utf-8",
            )
            add_spec_iteration(project.project_root, title="Pagos")

            audit = audit_sdd_project(project.project_root)
            self.assertTrue(audit.is_healthy)
            self.assertEqual(audit.missing_items, ())
            self.assertEqual(audit.detected_ides, ("opencode", "antigravity", "grok"))
            self.assertEqual(len(audit.specs), 2)
            self.assertEqual(audit.specs[0].done_tasks, 2)
            self.assertEqual(audit.specs[0].pending_tasks, 1)

            report = format_audit_report(audit)
            self.assertIn("OK (saludable)", report)
            self.assertIn("2/3 completadas", report)

    def test_audit_detects_missing_files_and_doctor_returns_exit_code_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = create_sdd_project(
                ScaffoldConfig(project_name="roto", base_dir=Path(tmp))
            )
            (project.project_root / "MEMORY.md").unlink()
            (project.project_root / "specs" / "001" / "plan.md").unlink()

            audit = audit_sdd_project(project.project_root)
            self.assertFalse(audit.is_healthy)
            self.assertIn("MEMORY.md", audit.missing_items)
            self.assertFalse(audit.specs[0].has_plan)

            out_status = io.StringIO()
            err_status = io.StringIO()
            self.assertEqual(
                main(
                    argv=["status", str(project.project_root)],
                    out_stream=out_status,
                    err_stream=err_status,
                ),
                0,
            )
            self.assertIn("MEMORY.md", out_status.getvalue())

            out_doctor = io.StringIO()
            err_doctor = io.StringIO()
            self.assertEqual(
                main(
                    argv=["doctor", str(project.project_root)],
                    out_stream=out_doctor,
                    err_stream=err_doctor,
                ),
                1,
            )

    def test_audit_accepts_spec_kit_constitution_location(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = create_sdd_project(
                ScaffoldConfig(
                    project_name="speckit-ok",
                    base_dir=Path(tmp),
                    ides=("spec-kit",),
                )
            )
            audit = audit_sdd_project(project.project_root)
            self.assertTrue(audit.is_healthy)
            self.assertEqual(audit.constitution_path, Path(".specify/memory/constitution.md"))

    def test_audit_nonexistent_directory_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(InvalidProjectError):
                audit_sdd_project(Path(tmp) / "no-existe")


if __name__ == "__main__":
    unittest.main()
