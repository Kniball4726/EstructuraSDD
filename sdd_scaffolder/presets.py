"""Perfiles preconfigurados de stack tecnológico para el scaffolding SDD."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from .suggestions import format_suggestion


@dataclass(frozen=True)
class ProjectPreset:
    """Define valores de plantilla y convenciones asociadas a un stack."""

    name: str
    runtime_stack: str
    code_conventions: str
    test_strategy: str
    gitignore_template: str


DEFAULT_PRESET_NAME: str = "generic"

PRESET_ORDER: tuple[str, ...] = (
    "generic",
    "python",
    "node",
    "go",
    "rust",
    "java",
    "dotnet",
    "php",
)

PRESETS: Mapping[str, ProjectPreset] = MappingProxyType(
    {
        "generic": ProjectPreset(
            name="generic",
            runtime_stack="_Por definir._",
            code_conventions="_Linter, formateador, tipado y estilo._",
            test_strategy="Pruebas unitarias y de integración en `tests/`.",
            gitignore_template="gitignore_generic.tmpl",
        ),
        "python": ProjectPreset(
            name="python",
            runtime_stack="Python 3.11+ (entorno virtual `.venv`)",
            code_conventions="PEP 8, tipado estático (`mypy`/`pyright`), `ruff` para lint y formato.",
            test_strategy="`pytest` o `python -m unittest discover -s tests -v`.",
            gitignore_template="gitignore_python.tmpl",
        ),
        "node": ProjectPreset(
            name="node",
            runtime_stack="Node.js 20+ / TypeScript",
            code_conventions="TypeScript estricto, ESLint y Prettier.",
            test_strategy="`npm test` / Vitest o Jest en `tests/`.",
            gitignore_template="gitignore_node.tmpl",
        ),
        "go": ProjectPreset(
            name="go",
            runtime_stack="Go 1.22+ (módulos Go)",
            code_conventions="`gofmt`, `go vet`, `golangci-lint` y paquetes idiomáticos en `internal/`.",
            test_strategy="`go test ./...` con pruebas de unidad e integración.",
            gitignore_template="gitignore_go.tmpl",
        ),
        "rust": ProjectPreset(
            name="rust",
            runtime_stack="Rust 2021+ (Cargo)",
            code_conventions="`rustfmt`, `cargo clippy -- -D warnings` y módulos cohesivos.",
            test_strategy="`cargo test` (pruebas unitarias y `tests/`).",
            gitignore_template="gitignore_rust.tmpl",
        ),
        "java": ProjectPreset(
            name="java",
            runtime_stack="Java 21+ (Maven)",
            code_conventions="Convenciones estándar de Java, Checkstyle/Spotless y arquitectura por paquetes.",
            test_strategy="`mvn test` con JUnit 5.",
            gitignore_template="gitignore_java.tmpl",
        ),
        "dotnet": ProjectPreset(
            name="dotnet",
            runtime_stack=".NET 8+ / C#",
            code_conventions="Nullable reference types, `dotnet format` y analizadores de Roslyn.",
            test_strategy="`dotnet test` con xUnit.",
            gitignore_template="gitignore_dotnet.tmpl",
        ),
        "php": ProjectPreset(
            name="php",
            runtime_stack="PHP 8.3+ (Composer / PSR-4)",
            code_conventions="`declare(strict_types=1)`, PSR-12, PHPStan y PHP-CS-Fixer.",
            test_strategy="`composer test` / PHPUnit en `tests/`.",
            gitignore_template="gitignore_php.tmpl",
        ),
    }
)


def get_preset(name: str) -> ProjectPreset:
    """Obtiene un perfil válido por nombre (insensible a mayúsculas)."""
    key = name.strip().lower()
    if key not in PRESETS:
        available = ", ".join(PRESET_ORDER)
        suggestion = format_suggestion(key, PRESET_ORDER)
        raise ValueError(
            f"Perfil '{name}' no reconocido.{suggestion} Opciones válidas: {available}."
        )
    return PRESETS[key]


def parse_preset_selection(raw: str) -> str:
    """Convierte selección interactiva (`''`, `'1'`, `'python'`) en una clave de perfil válida."""
    cleaned = raw.strip().lower()
    if not cleaned:
        return DEFAULT_PRESET_NAME
    if cleaned.isdigit():
        index = int(cleaned) - 1
        if not (0 <= index < len(PRESET_ORDER)):
            raise ValueError(
                f"Opción de perfil '{cleaned}' fuera de rango. Elige entre 1 y {len(PRESET_ORDER)}."
            )
        return PRESET_ORDER[index]
    return get_preset(cleaned).name
