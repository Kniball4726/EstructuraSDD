"""Constructores de scaffolding para stacks compilados (Go, Rust, Java, .NET)."""

from __future__ import annotations

from pathlib import Path

from ..template_loader import render_stack_template
from .context import StackContext, stack_template_vars


def build_go_stack(ctx: StackContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Genera scaffolding idiomático de Go (`go.mod`, `cmd/<app>`, `internal/app`)."""
    variables = stack_template_vars(ctx)
    cmd_dir = Path("cmd") / variables["slug"]
    internal_app_dir = Path("internal") / "app"
    dirs = [Path("cmd"), cmd_dir, Path("internal"), internal_app_dir]
    files = [
        (
            Path("go.mod"),
            render_stack_template("go_mod.tmpl", variables, ctx.templates_dir),
        ),
        (
            cmd_dir / "main.go",
            render_stack_template("go_main.go.tmpl", variables, ctx.templates_dir),
        ),
        (
            internal_app_dir / "app.go",
            render_stack_template("go_app.go.tmpl", variables, ctx.templates_dir),
        ),
        (
            internal_app_dir / "app_test.go",
            render_stack_template("go_app_test.go.tmpl", variables, ctx.templates_dir),
        ),
    ]
    return dirs, files


def build_rust_stack(ctx: StackContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Genera scaffolding de Cargo (`Cargo.toml`, `lib.rs`, `main.rs`, `tests/`)."""
    variables = stack_template_vars(ctx)
    files = [
        (
            Path("Cargo.toml"),
            render_stack_template("rust_cargo.toml.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path(ctx.src_dir) / "lib.rs",
            render_stack_template("rust_lib.rs.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path(ctx.src_dir) / "main.rs",
            render_stack_template("rust_main.rs.tmpl", variables, ctx.templates_dir),
        ),
        (
            Path("tests") / "integration_test.rs",
            render_stack_template("rust_integration_test.rs.tmpl", variables, ctx.templates_dir),
        ),
    ]
    return [], files


def build_java_stack(ctx: StackContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Genera scaffolding Maven Java 21 con JUnit 5."""
    variables = stack_template_vars(ctx)
    java_pkg = variables["java_pkg"]
    main_pkg = Path(ctx.src_dir) / "main" / "java" / "com" / "example" / java_pkg
    test_pkg = Path(ctx.src_dir) / "test" / "java" / "com" / "example" / java_pkg
    dirs = [
        Path(ctx.src_dir) / "main",
        Path(ctx.src_dir) / "main" / "java",
        Path(ctx.src_dir) / "main" / "java" / "com",
        Path(ctx.src_dir) / "main" / "java" / "com" / "example",
        main_pkg,
        Path(ctx.src_dir) / "test",
        Path(ctx.src_dir) / "test" / "java",
        Path(ctx.src_dir) / "test" / "java" / "com",
        Path(ctx.src_dir) / "test" / "java" / "com" / "example",
        test_pkg,
    ]
    files = [
        (
            Path("pom.xml"),
            render_stack_template("java_pom.xml.tmpl", variables, ctx.templates_dir),
        ),
        (
            main_pkg / "App.java",
            render_stack_template("java_app.java.tmpl", variables, ctx.templates_dir),
        ),
        (
            test_pkg / "AppTest.java",
            render_stack_template("java_app_test.java.tmpl", variables, ctx.templates_dir),
        ),
    ]
    return dirs, files


def build_dotnet_stack(ctx: StackContext) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Genera scaffolding .NET 8 / C# con proyecto principal y proyecto xUnit."""
    variables = stack_template_vars(ctx)
    pascal = variables["pascal_name"]
    app_dir = Path(ctx.src_dir) / pascal
    tests_dir = Path("tests") / f"{pascal}.Tests"
    dirs = [app_dir, tests_dir]
    files = [
        (
            app_dir / f"{pascal}.csproj",
            render_stack_template("dotnet_app.csproj.tmpl", variables, ctx.templates_dir),
        ),
        (
            app_dir / "Program.cs",
            render_stack_template("dotnet_program.cs.tmpl", variables, ctx.templates_dir),
        ),
        (
            tests_dir / f"{pascal}.Tests.csproj",
            render_stack_template("dotnet_tests.csproj.tmpl", variables, ctx.templates_dir),
        ),
        (
            tests_dir / "SmokeTests.cs",
            render_stack_template("dotnet_smoke_tests.cs.tmpl", variables, ctx.templates_dir),
        ),
    ]
    return dirs, files
