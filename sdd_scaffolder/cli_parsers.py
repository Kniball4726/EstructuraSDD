"""Constructores de parsers para `init`, `list`, `status`, `doctor` y `completion`."""

from __future__ import annotations

import argparse

from ._version import __version__
from .app_types import APP_TYPE_ORDER, DEFAULT_APP_TYPE
from .cli_completion import SUPPORTED_SHELLS
from .cli_config_command import build_config_parser
from .cli_extension_parsers import build_add_ide_parser, build_add_spec_parser
from .cli_mcp_parsers import (
    build_add_mcp_parser,
    build_remove_mcp_parser,
    build_sync_mcp_parser,
)
from .cli_parser_helpers import (
    add_dry_run_argument,
    add_no_banner_argument,
    add_no_color_argument,
    add_preset_and_templates_arguments,
    add_project_path_argument,
)
from .config import DEFAULT_SRC_DIR
from .ide_profiles import IDE_ORDER
from .mcp_catalog import MCP_ORDER
from .presets import DEFAULT_PRESET_NAME, PRESET_ORDER

__all__ = [
    "build_add_ide_parser",
    "build_add_mcp_parser",
    "build_add_spec_parser",
    "build_audit_parser",
    "build_completion_parser",
    "build_config_parser",
    "build_init_parser",
    "build_list_parser",
    "build_parser",
    "build_remove_mcp_parser",
    "build_sync_mcp_parser",
]

_INIT_EPILOG: str = (
    "Ejemplos:\n"
    "  sdd-init\n"
    "  sdd-init list\n"
    "  sdd-init mi-api --ide opencode,antigravity --mcp filesystem,context7 --type api --preset python\n"
    "  sdd-init mi-proyecto --ide all --dry-run\n"
    '  sdd-init add-spec mi-proyecto --title "Autenticación"\n'
    "  sdd-init add-ide mi-proyecto --ide cursor,claude-code\n"
    "  sdd-init add-mcp mi-proyecto --mcp github,postgres\n"
    "  sdd-init doctor mi-proyecto --json"
)


def _add_init_target_arguments(parser: argparse.ArgumentParser) -> None:
    """Registra nombre, destino, IDEs y MCPs del comando `init`."""
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help="Muestra la versión instalada de sdd-init y sale.",
    )
    parser.add_argument(
        "project_name",
        nargs="?",
        help="Nombre del proyecto (carpeta raíz). Si se omite, se solicitará por consola.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help=(
            "Directorio padre donde se creará la carpeta del proyecto "
            "(en modo interactivo se pregunta si se omite; por defecto: "
            "preferencia guardada o directorio actual)."
        ),
    )
    parser.add_argument(
        "--ide",
        default=None,
        help=(
            "IDE o agente(s) separados por coma (o 'all'). "
            f"Opciones: {', '.join(IDE_ORDER)}. En modo interactivo se pregunta por consola."
        ),
    )
    parser.add_argument(
        "--mcp",
        default=None,
        help=(
            "Servidores MCP a preconfigurar separados por coma ('all' o 'none'). "
            f"Opciones: {', '.join(MCP_ORDER)}."
        ),
    )


def _add_init_stack_and_mode_arguments(parser: argparse.ArgumentParser) -> None:
    """Registra tipo de desarrollo, stack, carpeta fuente y modos de ejecución de `init`."""
    parser.add_argument(
        "--src-dir",
        default=None,
        help=f"Nombre de la carpeta para el código fuente (por defecto: {DEFAULT_SRC_DIR}).",
    )
    parser.add_argument(
        "--type",
        dest="app_type",
        default=None,
        help=(
            f"Tipo de desarrollo para adaptar guías SDD ({', '.join(APP_TYPE_ORDER)}; "
            f"por defecto: {DEFAULT_APP_TYPE})."
        ),
    )
    add_preset_and_templates_arguments(
        parser,
        (
            f"Perfil de stack para constitution.md y .gitignore ({', '.join(PRESET_ORDER)}; "
            f"por defecto: {DEFAULT_PRESET_NAME})."
        ),
        default_preset=None,
    )
    add_dry_run_argument(
        parser, "Muestra los archivos que se generarían sin escribir en disco."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Sobrescribe archivos si la carpeta del proyecto ya existe.",
    )
    add_no_banner_argument(parser)
    add_no_color_argument(parser)


def build_init_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para crear un proyecto SDD."""
    parser = argparse.ArgumentParser(
        prog="sdd-init",
        description=(
            "Genera automáticamente el scaffolding de Spec-Driven Development (SDD). "
            "Subcomandos: 'list', 'config', 'add-spec', 'add-ide', 'add-mcp', "
            "'remove-mcp', 'sync-mcp', 'status', 'doctor' y 'completion'."
        ),
        epilog=_INIT_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    _add_init_target_arguments(parser)
    _add_init_stack_and_mode_arguments(parser)
    return parser


def build_list_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para el subcomando `list`."""
    parser = argparse.ArgumentParser(
        prog="sdd-init list",
        description="Muestra los IDEs, perfiles de stack y servidores MCP soportados.",
    )
    add_no_banner_argument(parser)
    add_no_color_argument(parser)
    return parser


def build_audit_parser(command_name: str) -> argparse.ArgumentParser:
    """Construye el parser de argumentos para `status` y `doctor`."""
    parser = argparse.ArgumentParser(
        prog=f"sdd-init {command_name}",
        description=(
            "Audita un proyecto SDD existente mostrando IDEs detectados, archivos faltantes "
            "y avance de tareas en cada spec."
        ),
    )
    add_project_path_argument(
        parser,
        "Ruta raíz del proyecto SDD a inspeccionar (por defecto: directorio actual).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Imprime el resultado de la auditoría en formato JSON estructurado.",
    )
    add_no_color_argument(parser)
    return parser


def build_completion_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para `sdd-init completion`."""
    shells = ", ".join(SUPPORTED_SHELLS)
    parser = argparse.ArgumentParser(
        prog="sdd-init completion",
        description=f"Genera scripts de autocompletado de shell ({shells}).",
    )
    parser.add_argument("shell", help=f"Shell objetivo: {shells}.")
    add_no_color_argument(parser)
    return parser


def build_parser() -> argparse.ArgumentParser:
    """Alias retrocompatible de `build_init_parser`."""
    return build_init_parser()
