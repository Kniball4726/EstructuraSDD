"""Constructores de parsers `argparse` para subcomandos MCP (`add-mcp`, `remove-mcp`, `sync-mcp`)."""

from __future__ import annotations

import argparse

from .cli_parser_helpers import (
    add_dry_run_argument,
    add_ide_filter_argument,
    add_no_banner_argument,
    add_no_color_argument,
    add_project_path_argument,
)
from .mcp_catalog import MCP_ORDER


def build_add_mcp_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para el subcomando `add-mcp`."""
    mcp_choices_help = ", ".join(MCP_ORDER)
    parser = argparse.ArgumentParser(
        prog="sdd-init add-mcp",
        description=(
            "Agrega o actualiza servidores MCP en los archivos de configuración nativos "
            "de los IDEs detectados en un proyecto SDD existente."
        ),
    )
    add_project_path_argument(
        parser, "Ruta raíz del proyecto SDD (por defecto: directorio actual)."
    )
    parser.add_argument(
        "--mcp",
        default=None,
        help=f"Servidores MCP a agregar separados por coma (o 'all'). Opciones: {mcp_choices_help}.",
    )
    add_ide_filter_argument(parser, "Limita o fuerza los IDEs destino separados por coma.")
    add_dry_run_argument(
        parser,
        "Simula la operación mostrando qué archivos MCP se actualizarían sin escribirlos.",
    )
    add_no_banner_argument(parser)
    add_no_color_argument(parser)
    return parser


def build_remove_mcp_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para el subcomando `remove-mcp`."""
    mcp_choices_help = ", ".join(MCP_ORDER)
    parser = argparse.ArgumentParser(
        prog="sdd-init remove-mcp",
        description=(
            "Elimina uno o más servidores MCP de las configuraciones nativas de los IDEs "
            "de un proyecto SDD existente."
        ),
    )
    add_project_path_argument(
        parser, "Ruta raíz del proyecto SDD (por defecto: directorio actual)."
    )
    parser.add_argument(
        "--mcp",
        required=True,
        help=(
            "Servidores MCP a eliminar separados por coma (o 'all'). "
            f"Claves del catálogo: {mcp_choices_help} (también acepta nombres personalizados)."
        ),
    )
    add_ide_filter_argument(parser, "Limita los IDEs destino separados por coma.")
    add_dry_run_argument(
        parser, "Muestra qué archivos MCP se modificarían sin escribir en disco."
    )
    add_no_color_argument(parser)
    return parser


def build_sync_mcp_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para el subcomando `sync-mcp`."""
    parser = argparse.ArgumentParser(
        prog="sdd-init sync-mcp",
        description=(
            "Sincroniza la unión de servidores MCP activos entre todos los IDEs compatibles "
            "detectados en un proyecto SDD."
        ),
    )
    add_project_path_argument(
        parser, "Ruta raíz del proyecto SDD (por defecto: directorio actual)."
    )
    add_ide_filter_argument(parser, "Limita los IDEs a sincronizar separados por coma.")
    add_dry_run_argument(
        parser, "Muestra qué archivos MCP se sincronizarían sin escribir en disco."
    )
    add_no_color_argument(parser)
    return parser
