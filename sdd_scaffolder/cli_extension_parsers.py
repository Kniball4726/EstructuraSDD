"""Constructores de parsers para subcomandos de extensión (`add-spec`, `add-ide`, `add-mcp`)."""

from __future__ import annotations

import argparse
from pathlib import Path

from .app_types import APP_TYPE_ORDER, DEFAULT_APP_TYPE
from .ide_profiles import IDE_ORDER
from .mcp_catalog import MCP_ORDER
from .presets import DEFAULT_PRESET_NAME, PRESET_ORDER


def add_project_path_argument(parser: argparse.ArgumentParser, help_text: str) -> None:
    """Registra el argumento posicional opcional `project_path`."""
    parser.add_argument(
        "project_path",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help=help_text,
    )


def add_no_color_argument(parser: argparse.ArgumentParser) -> None:
    """Registra el flag global `--no-color`."""
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Desactiva colores ANSI en la salida de consola.",
    )


def add_no_banner_argument(parser: argparse.ArgumentParser) -> None:
    """Registra el flag `--no-banner` para ocultar el encabezado de bienvenida."""
    parser.add_argument(
        "--no-banner",
        action="store_true",
        help="Oculta el banner de bienvenida en los menús interactivos.",
    )


def add_preset_and_templates_arguments(
    parser: argparse.ArgumentParser,
    preset_help: str,
    *,
    default_preset: str | None = DEFAULT_PRESET_NAME,
) -> None:
    """Registra los flags reutilizados `--preset` y `--templates-dir`."""
    parser.add_argument("--preset", default=default_preset, help=preset_help)
    parser.add_argument(
        "--templates-dir",
        type=Path,
        default=None,
        help="Carpeta opcional con archivos .tmpl propios para sobrescribir plantillas base.",
    )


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
    add_project_path_argument(parser, "Ruta raíz del proyecto SDD (por defecto: directorio actual).")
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
        help=f"Tipo de desarrollo para la spec ({app_type_choices_help}; por defecto: {DEFAULT_APP_TYPE}).",
    )
    add_preset_and_templates_arguments(
        parser,
        f"Perfil de verificación para plan.md ({preset_choices_help}; por defecto: {DEFAULT_PRESET_NAME}).",
    )
    add_no_color_argument(parser)
    return parser


def build_add_ide_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para el subcomando `add-ide`."""
    ide_choices_help = ", ".join(IDE_ORDER)
    mcp_choices_help = ", ".join(MCP_ORDER)
    preset_choices_help = ", ".join(PRESET_ORDER)
    parser = argparse.ArgumentParser(
        prog="sdd-init add-ide",
        description=(
            "Agrega scaffolding de nuevos IDEs/agentes a un proyecto SDD existente "
            "sin sobrescribir archivos previos salvo que se indique --force."
        ),
    )
    add_project_path_argument(parser, "Ruta raíz del proyecto SDD (por defecto: directorio actual).")
    parser.add_argument(
        "--ide",
        default=None,
        help=f"IDE o agente(s) a agregar separados por coma (o 'all'). Opciones: {ide_choices_help}.",
    )
    parser.add_argument(
        "--mcp",
        default=None,
        help=f"Servidores MCP opcionales para los nuevos IDEs separados por coma. Opciones: {mcp_choices_help}.",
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
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula la operación mostrando qué archivos se crearían o conservarían.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Sobrescribe archivos del IDE si ya existían en el proyecto.",
    )
    add_no_banner_argument(parser)
    add_no_color_argument(parser)
    return parser


def build_add_mcp_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para el subcomando `add-mcp`."""
    ide_choices_help = ", ".join(IDE_ORDER)
    mcp_choices_help = ", ".join(MCP_ORDER)
    parser = argparse.ArgumentParser(
        prog="sdd-init add-mcp",
        description=(
            "Agrega o actualiza servidores MCP en los archivos de configuración nativos "
            "de los IDEs detectados en un proyecto SDD existente."
        ),
    )
    add_project_path_argument(parser, "Ruta raíz del proyecto SDD (por defecto: directorio actual).")
    parser.add_argument(
        "--mcp",
        default=None,
        help=f"Servidores MCP a agregar separados por coma (o 'all'). Opciones: {mcp_choices_help}.",
    )
    parser.add_argument(
        "--ide",
        default=None,
        help=f"Limita o fuerza los IDEs destino separados por coma. Opciones: {ide_choices_help}.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula la operación mostrando qué archivos MCP se actualizarían sin escribirlos.",
    )
    add_no_banner_argument(parser)
    add_no_color_argument(parser)
    return parser


def build_remove_mcp_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para el subcomando `remove-mcp`."""
    ide_choices_help = ", ".join(IDE_ORDER)
    mcp_choices_help = ", ".join(MCP_ORDER)
    parser = argparse.ArgumentParser(
        prog="sdd-init remove-mcp",
        description=(
            "Elimina uno o más servidores MCP de las configuraciones nativas de los IDEs "
            "de un proyecto SDD existente."
        ),
    )
    add_project_path_argument(parser, "Ruta raíz del proyecto SDD (por defecto: directorio actual).")
    parser.add_argument(
        "--mcp",
        required=True,
        help=(
            "Servidores MCP a eliminar separados por coma (o 'all'). "
            f"Claves del catálogo: {mcp_choices_help} (también acepta nombres personalizados)."
        ),
    )
    parser.add_argument(
        "--ide",
        default=None,
        help=f"Limita los IDEs destino separados por coma. Opciones: {ide_choices_help}.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Muestra qué archivos MCP se modificarían sin escribir en disco.",
    )
    add_no_color_argument(parser)
    return parser


def build_sync_mcp_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para el subcomando `sync-mcp`."""
    ide_choices_help = ", ".join(IDE_ORDER)
    parser = argparse.ArgumentParser(
        prog="sdd-init sync-mcp",
        description=(
            "Sincroniza la unión de servidores MCP activos entre todos los IDEs compatibles "
            "detectados en un proyecto SDD."
        ),
    )
    add_project_path_argument(parser, "Ruta raíz del proyecto SDD (por defecto: directorio actual).")
    parser.add_argument(
        "--ide",
        default=None,
        help=f"Limita los IDEs a sincronizar separados por coma. Opciones: {ide_choices_help}.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Muestra qué archivos MCP se sincronizarían sin escribir en disco.",
    )
    add_no_color_argument(parser)
    return parser
