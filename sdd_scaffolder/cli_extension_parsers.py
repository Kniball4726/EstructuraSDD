"""Constructores de parsers `argparse` para `add-spec` y `add-ide` (+ re-exports comunes)."""

from __future__ import annotations

import argparse

from .app_types import APP_TYPE_ORDER, DEFAULT_APP_TYPE
from .cli_mcp_parsers import (
    build_add_mcp_parser,
    build_remove_mcp_parser,
    build_sync_mcp_parser,
)
from .cli_parser_helpers import (
    add_dry_run_argument,
    add_ide_filter_argument,
    add_no_banner_argument,
    add_no_color_argument,
    add_preset_and_templates_arguments,
    add_project_path_argument,
)
from .mcp_catalog import MCP_ORDER
from .presets import DEFAULT_PRESET_NAME, PRESET_ORDER

__all__ = [
    "add_dry_run_argument",
    "add_ide_filter_argument",
    "add_no_banner_argument",
    "add_no_color_argument",
    "add_preset_and_templates_arguments",
    "add_project_path_argument",
    "build_add_ide_parser",
    "build_add_mcp_parser",
    "build_add_spec_parser",
    "build_remove_mcp_parser",
    "build_sync_mcp_parser",
]


def build_add_spec_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para el subcomando `add-spec`."""
    preset_choices_help = ", ".join(PRESET_ORDER)
    app_type_choices_help = ", ".join(APP_TYPE_ORDER)
    parser = argparse.ArgumentParser(
        prog="sdd-init add-spec",
        description=(
            "Crea automáticamente la siguiente carpeta secuencial (002/, 003/...) "
            "dentro de specs/ con spec.md, plan.md y tasks.md."
        ),
    )
    add_project_path_argument(
        parser, "Ruta raíz del proyecto SDD (por defecto: directorio actual)."
    )
    parser.add_argument(
        "-t",
        "--title",
        default=None,
        help="Título breve opcional de la especificación o funcionalidad.",
    )
    parser.add_argument(
        "--src-dir",
        default=None,
        help="Nombre de la carpeta de código fuente referenciada en plan.md.",
    )
    parser.add_argument(
        "--type",
        dest="app_type",
        default=DEFAULT_APP_TYPE,
        help=(
            f"Tipo de desarrollo para la spec ({app_type_choices_help}; "
            f"por defecto: {DEFAULT_APP_TYPE})."
        ),
    )
    add_preset_and_templates_arguments(
        parser,
        f"Perfil de verificación para plan.md ({preset_choices_help}; por defecto: {DEFAULT_PRESET_NAME}).",
    )
    add_no_color_argument(parser)
    return parser


def build_add_ide_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para el subcomando `add-ide`."""
    mcp_choices_help = ", ".join(MCP_ORDER)
    preset_choices_help = ", ".join(PRESET_ORDER)
    parser = argparse.ArgumentParser(
        prog="sdd-init add-ide",
        description=(
            "Agrega scaffolding de nuevos IDEs/agentes a un proyecto SDD existente "
            "sin sobrescribir archivos previos salvo que se indique --force."
        ),
    )
    add_project_path_argument(
        parser, "Ruta raíz del proyecto SDD (por defecto: directorio actual)."
    )
    add_ide_filter_argument(parser, "IDE o agente(s) a agregar separados por coma (o 'all').")
    parser.add_argument(
        "--mcp",
        default=None,
        help=(
            "Servidores MCP opcionales para los nuevos IDEs separados por coma. "
            f"Opciones: {mcp_choices_help}."
        ),
    )
    parser.add_argument(
        "--src-dir",
        default=None,
        help="Nombre de la carpeta de código fuente (por defecto se detecta automáticamente).",
    )
    add_preset_and_templates_arguments(
        parser,
        f"Perfil de stack ({preset_choices_help}; por defecto: {DEFAULT_PRESET_NAME}).",
    )
    add_dry_run_argument(
        parser,
        "Simula la operación mostrando qué archivos se crearían o conservarían.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Sobrescribe archivos del IDE si ya existían en el proyecto.",
    )
    add_no_banner_argument(parser)
    add_no_color_argument(parser)
    return parser
