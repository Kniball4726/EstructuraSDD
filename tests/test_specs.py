"""Pruebas para el servicio de creación secuencial de specs (`add-spec`)."""

from __future__ import annotations

import tempfile
import unittest
from datetime import date
from pathlib import Path

from sdd_scaffolder import (
    InvalidProjectError,
    ScaffoldConfig,
    add_spec_iteration,
    create_sdd_project,
    find_next_spec_id,
)


class TestSpecsService(unittest.TestCase):
    def test_find_next_spec_id_increments_and_preserves_padding(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            specs_dir = Path(tmp) / "specs"
            specs_dir.mkdir()
            self.assertEqual(find_next_spec_id(specs_dir), "001")

            (specs_dir / "001").mkdir()
            self.assertEqual(find_next_spec_id(specs_dir), "002")

            (specs_dir / "009-auth").mkdir()
            self.assertEqual(find_next_spec_id(specs_dir), "010")

            (specs_dir / "readme.md").write_text("ignorar", encoding="utf-8")
            self.assertEqual(find_next_spec_id(specs_dir), "010")

    def test_add_spec_iteration_creates_sequential_files_with_title(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = create_sdd_project(
                ScaffoldConfig(project_name="tienda-api", base_dir=Path(tmp))
            )

            spec_2 = add_spec_iteration(
                project_root=project.project_root,
                title="Carrito de compras",
                preset="python",
                created_on=date(2026, 12, 6),
            )
            self.assertEqual(spec_2.spec_id, "002")
            self.assertEqual(spec_2.spec_dir, project.project_root.resolve() / "specs" / "002")

            spec_md = (spec_2.spec_dir / "spec.md").read_text(encoding="utf-8")
            plan_md = (spec_2.spec_dir / "plan.md").read_text(encoding="utf-8")
            tasks_md = (spec_2.spec_dir / "tasks.md").read_text(encoding="utf-8")

            self.assertIn("Spec 002: Carrito de compras — tienda-api", spec_md)
            self.assertIn("2026-12-06", spec_md)
            self.assertIn("pytest", plan_md)
            self.assertIn("specs/002/plan.md", tasks_md)

            spec_3 = add_spec_iteration(project_root=project.project_root)
            self.assertEqual(spec_3.spec_id, "003")

    def test_add_spec_rejects_missing_or_non_sdd_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(InvalidProjectError):
                add_spec_iteration(Path(tmp) / "no-existe")

            plain_dir = Path(tmp) / "sin-specs"
            plain_dir.mkdir()
            with self.assertRaises(InvalidProjectError):
                add_spec_iteration(plain_dir)


if __name__ == "__main__":
    unittest.main()
