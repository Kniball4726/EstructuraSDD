"""Pruebas unitarias e integración para el scaffolding nativo por lenguaje/stack."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import tomllib
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from sdd_scaffolder import (
    PRESET_ORDER,
    ScaffoldConfig,
    audit_sdd_project,
    create_sdd_project,
)
from sdd_scaffolder.presets import parse_preset_selection
from sdd_scaffolder.stack_builders.context import (
    to_java_package,
    to_pascal_case,
    to_slug,
    to_snake_case,
)


class TestStackBuilders(unittest.TestCase):
    def test_identifier_normalizers_handle_hyphens_and_leading_digits(self) -> None:
        self.assertEqual(to_slug("Mi API 2026"), "mi-api-2026")
        self.assertEqual(to_snake_case("Mi-API"), "mi_api")
        self.assertEqual(to_pascal_case("mi-api-rest"), "MiApiRest")
        self.assertEqual(to_java_package("mi-api-rest"), "miapirest")

        self.assertTrue(to_slug("2026-service")[0].isalpha())
        self.assertTrue(to_snake_case("2026-service")[0].isalpha())
        self.assertTrue(to_pascal_case("2026-service")[0].isalpha())
        self.assertTrue(to_java_package("2026-service")[0].isalpha())

    def test_parse_preset_selection_numbers_names_and_suggestions(self) -> None:
        self.assertEqual(parse_preset_selection(""), "generic")
        for idx, name in enumerate(PRESET_ORDER, start=1):
            self.assertEqual(parse_preset_selection(str(idx)), name)
            self.assertEqual(parse_preset_selection(name), name)

        with self.assertRaises(ValueError) as ctx:
            parse_preset_selection("rustt")
        self.assertIn("¿Quisiste decir 'rust'?", str(ctx.exception))

    def test_python_stack_generates_runnable_project_and_respects_src_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = create_sdd_project(
                ScaffoldConfig(
                    project_name="mi-api",
                    base_dir=Path(tmp),
                    preset="python",
                    src_dir="app",
                )
            ).project_root

            pyproject = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
            self.assertEqual(pyproject["project"]["name"], "mi-api")
            self.assertEqual(pyproject["tool"]["setuptools"]["packages"]["find"]["where"], ["app"])
            self.assertTrue((root / "app" / "mi_api" / "__init__.py").is_file())
            self.assertTrue((root / "app" / "mi_api" / "main.py").is_file())
            self.assertTrue((root / "tests" / "test_smoke.py").is_file())
            self.assertTrue(audit_sdd_project(root).is_healthy)

            # La prueba de humo generada debe ejecutarse y pasar inmediatamente
            proc = subprocess.run(
                [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)

    def test_node_and_php_stacks_generate_valid_json_and_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            node_root = create_sdd_project(
                ScaffoldConfig(project_name="web-ts", base_dir=Path(tmp), preset="node")
            ).project_root
            pkg = json.loads((node_root / "package.json").read_text(encoding="utf-8"))
            tsconfig = json.loads((node_root / "tsconfig.json").read_text(encoding="utf-8"))
            self.assertEqual(pkg["name"], "web-ts")
            self.assertTrue(tsconfig["compilerOptions"]["strict"])
            self.assertTrue((node_root / "src" / "index.ts").is_file())
            self.assertTrue((node_root / "tests" / "index.test.ts").is_file())
            self.assertIn("${name}", (node_root / "src" / "index.ts").read_text(encoding="utf-8"))
            self.assertTrue(audit_sdd_project(node_root).is_healthy)

            php_root = create_sdd_project(
                ScaffoldConfig(project_name="tienda-php", base_dir=Path(tmp), preset="php")
            ).project_root
            composer = json.loads((php_root / "composer.json").read_text(encoding="utf-8"))
            self.assertIn("TiendaPhp\\", composer["autoload"]["psr-4"])
            app_php = (php_root / "src" / "App.php").read_text(encoding="utf-8")
            self.assertIn("namespace TiendaPhp;", app_php)
            self.assertIn("$name", app_php)
            self.assertTrue((php_root / "tests" / "AppTest.php").is_file())
            self.assertIn("/vendor/", (php_root / ".gitignore").read_text(encoding="utf-8"))
            self.assertTrue(audit_sdd_project(php_root).is_healthy)

    def test_go_rust_java_and_dotnet_stacks_generate_idiomatic_structures(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            # Go
            go_root = create_sdd_project(
                ScaffoldConfig(project_name="svc-go", base_dir=Path(tmp), preset="go")
            ).project_root
            self.assertIn("module example.com/svc-go", (go_root / "go.mod").read_text(encoding="utf-8"))
            self.assertTrue((go_root / "cmd" / "svc-go" / "main.go").is_file())
            self.assertTrue((go_root / "internal" / "app" / "app.go").is_file())
            self.assertTrue((go_root / "internal" / "app" / "app_test.go").is_file())
            self.assertTrue(audit_sdd_project(go_root).is_healthy)

            # Rust
            rust_root = create_sdd_project(
                ScaffoldConfig(project_name="cli-rust", base_dir=Path(tmp), preset="rust")
            ).project_root
            cargo = tomllib.loads((rust_root / "Cargo.toml").read_text(encoding="utf-8"))
            self.assertEqual(cargo["package"]["name"], "cli-rust")
            self.assertTrue((rust_root / "src" / "lib.rs").is_file())
            self.assertTrue((rust_root / "src" / "main.rs").is_file())
            self.assertTrue((rust_root / "tests" / "integration_test.rs").is_file())
            self.assertIn("/target/", (rust_root / ".gitignore").read_text(encoding="utf-8"))
            self.assertTrue(audit_sdd_project(rust_root).is_healthy)

            # Java
            java_root = create_sdd_project(
                ScaffoldConfig(project_name="api-java", base_dir=Path(tmp), preset="java")
            ).project_root
            ET.fromstring((java_root / "pom.xml").read_text(encoding="utf-8"))
            self.assertTrue(
                (java_root / "src" / "main" / "java" / "com" / "example" / "apijava" / "App.java").is_file()
            )
            self.assertTrue(
                (java_root / "src" / "test" / "java" / "com" / "example" / "apijava" / "AppTest.java").is_file()
            )
            self.assertTrue(audit_sdd_project(java_root).is_healthy)

            # .NET
            dotnet_root = create_sdd_project(
                ScaffoldConfig(project_name="orders-net", base_dir=Path(tmp), preset="dotnet")
            ).project_root
            ET.fromstring(
                (dotnet_root / "src" / "OrdersNet" / "OrdersNet.csproj").read_text(encoding="utf-8")
            )
            ET.fromstring(
                (dotnet_root / "tests" / "OrdersNet.Tests" / "OrdersNet.Tests.csproj").read_text(
                    encoding="utf-8"
                )
            )
            program_cs = (dotnet_root / "src" / "OrdersNet" / "Program.cs").read_text(encoding="utf-8")
            self.assertIn('$"Hola desde {name}"', program_cs)
            self.assertTrue((dotnet_root / "tests" / "OrdersNet.Tests" / "SmokeTests.cs").is_file())
            self.assertTrue(audit_sdd_project(dotnet_root).is_healthy)


if __name__ == "__main__":
    unittest.main()
