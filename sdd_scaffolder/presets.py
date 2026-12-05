"""Perfiles preconfigurados de stack tecnológico para el scaffolding SDD."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class ProjectPreset:
    """Define valores de plantilla y convenciones asociadas a un stack."""

    name: str
    runtime_stack: str
    code_conventions: str
    test_strategy: str
    gitignore_template: str


DEFAULT_PRESET_NAME: str = "generic"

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
    }
)


def get_preset(name: str) -> ProjectPreset:
    """Obtiene un perfil válido por nombre (insensible a mayúsculas)."""
    key = name.strip().lower()
    if key not in PRESETS:
        available = ", ".join(sorted(PRESETS))
        raise ValueError(
            f"Perfil '{name}' no reconocido. Opciones válidas: {available}."
        )
    return PRESETS[key]
