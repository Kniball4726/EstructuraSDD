"""Constructores de scaffolding para stacks dinámicos/scripting (generic, Python, Node/TS, PHP)."""

from __future__ import annotations

from pathlib import Path

from ..template_loader import render_stack_template
from .context import StackContext, stack_template_vars


def build_generic_stack(_ctx: StackContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Perfil genérico: conserva la estructura SDD limpia sin archivos de lenguaje."""
    return [], []


def build_python_stack(ctx: StackContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Genera scaffolding moderno de Python (`pyproject.toml`, paquete en `src/` y prueba smoke)."""
    variables = stack_template_vars(ctx)
    pkg_dir = Path(ctx.src_dir) / variables["package_name"]
    dirs = [pkg_dir]
    files = [
        (
            Path("pyproject.toml"),
            render_stack_template("python_pyproject.toml.tmpl", variables, ctx.templates_dir),
        ),
        (
            pkg_dir / "__init__.py",
            render_stack_template("python_init.py.tmpl", variables, ctx.templates_dir),
        ),
        (
            pkg_dir / "main.py",
            render_stack_template("python_main.py.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path("tests") / "test_smoke.py",
            render_stack_template("python_test_smoke.py.tmpl", variables, ctx.templates_dir),
        ),
    ]
    return dirs, files


def build_node_stack(ctx: StackContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Genera scaffolding TypeScript/ESM para Node.js 20+."""
    variables = stack_template_vars(ctx)
    files = [
        (
            Path("package.json"),
            render_stack_template("node_package.json.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path("tsconfig.json"),
            render_stack_template("node_tsconfig.json.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path(ctx.src_dir) / "index.ts",
            render_stack_template("node_index.ts.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path("tests") / "index.test.ts",
            render_stack_template("node_test.ts.tmpl", variables, ctx.templates_dir),
        ),
    ]
    return [], files


def build_php_stack(ctx: StackContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Genera scaffolding PHP 8.3+ con Composer PSR-4 y PHPUnit."""
    variables = stack_template_vars(ctx)
    files = [
        (
            Path("composer.json"),
            render_stack_template("php_composer.json.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path(ctx.src_dir) / "App.php",
            render_stack_template("php_app.php.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path("tests") / "AppTest.php",
            render_stack_template("php_test.php.tmpl", variables, ctx.templates_dir),
        ),
    ]
    return [], files
