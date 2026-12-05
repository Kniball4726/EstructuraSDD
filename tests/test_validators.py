"""Pruebas unitarias para los validadores de nombres."""

from __future__ import annotations

import unittest

from sdd_scaffolder.validators import (
    ValidationError,
    validate_agent_dir_name,
    validate_directory_name,
    validate_project_name,
)


class TestValidators(unittest.TestCase):
    def test_valid_project_name_trims_whitespace(self) -> None:
        self.assertEqual(validate_project_name("  mi-proyecto_sdd  "), "mi-proyecto_sdd")

    def test_rejects_empty_or_whitespace_name(self) -> None:
        for invalid in ("", "   ", "\t\n"):
            with self.assertRaises(ValidationError):
                validate_project_name(invalid)

    def test_rejects_path_traversal_and_separators(self) -> None:
        for invalid in (".", "..", "../otro", "a/b", "a\\b"):
            with self.assertRaises(ValidationError):
                validate_project_name(invalid)

    def test_rejects_invalid_characters_and_trailing_dot(self) -> None:
        for invalid in ("proy:1", "proy*1", "proy?1", 'proy"1', "proy."):
            with self.assertRaises(ValidationError):
                validate_project_name(invalid)

    def test_rejects_windows_reserved_names(self) -> None:
        for reserved in ("CON", "nul", "AUX.txt", "COM1", "lpt9"):
            with self.assertRaises(ValidationError):
                validate_directory_name(reserved)

    def test_valid_agent_dir_allows_leading_dot(self) -> None:
        self.assertEqual(validate_agent_dir_name(".opencode"), ".opencode")
        self.assertEqual(validate_agent_dir_name(".agents"), ".agents")

    def test_invalid_agent_dir_rejected(self) -> None:
        for invalid in ("", ".", "..", ".bad/dir"):
            with self.assertRaises(ValidationError):
                validate_agent_dir_name(invalid)


if __name__ == "__main__":
    unittest.main()
