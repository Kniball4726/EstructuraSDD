"""Pruebas unitarias para el script de compilación multiplataforma."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

_SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "build_binary.py"
_SPEC = importlib.util.spec_from_file_location("build_binary", _SCRIPT_PATH)
assert _SPEC is not None and _SPEC.loader is not None
build_binary = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(build_binary)


class TestBuildBinaryScript(unittest.TestCase):
    def test_build_command_uses_windows_separator(self) -> None:
        cmd = build_binary.build_pyinstaller_command(
            "sdd-init-windows-x64",
            python_executable="python",
            path_sep=";",
        )
        add_data_idx = cmd.index("--add-data") + 1
        self.assertIn(";sdd_scaffolder/template_files", cmd[add_data_idx])
        self.assertEqual(cmd[cmd.index("--name") + 1], "sdd-init-windows-x64")

    def test_build_command_uses_posix_separator(self) -> None:
        cmd = build_binary.build_pyinstaller_command(
            "sdd-init-linux-x64",
            python_executable="python3",
            path_sep=":",
        )
        add_data_idx = cmd.index("--add-data") + 1
        self.assertIn(":sdd_scaffolder/template_files", cmd[add_data_idx])


if __name__ == "__main__":
    unittest.main()
