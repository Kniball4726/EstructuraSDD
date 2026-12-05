"""Interfaz de línea de comandos para crear, extender y auditar proyectos SDD."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import TextIO

from .config import DEFAULT_SRC_DIR, ScaffoldConfig
from .doctor import audit_sdd_project, format_audit_report
from .generator import ProjectExistsError, create_sdd_project
from .git_ops import GitInitError
from .ide_profiles import DEFAULT_IDES, IDE_ORDER, IDE_PROFILES
from .mcp_catalog import DEFAULT_MCPS, MCP_CATALOG, MCP_ORDER, ides_support_project_mcp
from .presets import DEFAULT_PRESET_NAME, PRESETS
from .specs import InvalidProjectError, add_spec_iteration
from .tree_formatter import format_directory_tree
from .validators import (
    ValidationError,
    validate_ides,
    validate_mcps,
    validate_project_name,
)

InputFn = Callable[[str], str]


def build_init_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para crear un proyecto SDD."""
    ide_choices_help = ", ".join(IDE_ORDER)
    mcp_choices_help = ", ".join(MCP_ORDER)
    parser = argparse.ArgumentParser(
        prog="sdd-init",
        description=(
            "Genera automáticamente el scaffolding de Spec-Driven Development (SDD). "
            "Subcomandos disponibles: 'add-spec', 'status' y 'doctor'."
        ),
        epilog=(
            "Ejemplos:\n"
            "  sdd-init\n"
            "  sdd-init mi-proyecto --ide opencode,antigravity --mcp filesystem,context7 --preset python --git\n"
            '  sdd-init add-spec mi-proyecto --title "Autenticación"\n'
            "  sdd-init status mi-proyecto\n"
            "  sdd-init doctor mi-proyecto"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "project_name",
        nargs="?",
        help="Nombre del proyecto (carpeta raíz). Si se omite, se solicitará por consola.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path.cwd(),
        help="Directorio padre donde se creará la carpeta del proyecto (por defecto: directorio actual).",
    )
    parser.add_argument(
        "--ide",
        default=None,
        help=(
            "IDE o agente(s) separados por coma (o 'all'). "
            f"Opciones: {ide_choices_help}. En modo interactivo se pregunta por consola."
        ),
    )
    parser.add_argument(
        "--mcp",
        default=None,
        help=(
            "Servidores MCP a preconfigurar separados por coma ('all' o 'none'). "
            f"Opciones: {mcp_choices_help}."
        ),
    )
    parser.add_argument(
        "--src-dir",
        default=DEFAULT_SRC_DIR,
        help=f"Nombre de la carpeta para el código fuente (por defecto: {DEFAULT_SRC_DIR}).",
    )
    parser.add_argument(
        "--preset",
        choices=sorted(PRESETS),
        default=DEFAULT_PRESET_NAME,
        help=f"Perfil de stack para constitution.md y .gitignore (por defecto: {DEFAULT_PRESET_NAME}).",
    )
    parser.add_argument(
        "--git",
        action="store_true",
        help="Inicializa un repositorio Git ('git init') en el proyecto generado.",
    )
    parser.add_argument(
        "--templates-dir",
        type=Path,
        default=None,
        help="Carpeta opcional con archivos .tmpl propios para sobrescribir las plantillas base.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Sobrescribe archivos si la carpeta del proyecto ya existe.",
    )
    return parser


def build_add_spec_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos para el subcomando `add-spec`."""
    parser = argparse.ArgumentParser(
        prog="sdd-init add-spec",
        description=(
            "Crea automáticamente la siguiente carpeta secuencial (002/, 003/...) "
            "dentro de specs/ con spec.md, plan.md y tasks.md."
        ),
    )
    parser.add_argument(
        "project_path",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Ruta raíz del proyecto SDD (por defecto: directorio actual).",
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
        "--preset",
        choices=sorted(PRESETS),
        default=DEFAULT_PRESET_NAME,
        help=f"Perfil de verificación para plan.md (por defecto: {DEFAULT_PRESET_NAME}).",
    )
    parser.add_argument(
        "--templates-dir",
        type=Path,
        default=None,
        help="Carpeta opcional con archivos .tmpl propios.",
    )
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
    parser.add_argument(
        "project_path",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Ruta raíz del proyecto SDD a inspeccionar (por defecto: directorio actual).",
    )
    return parser


def build_parser() -> argparse.ArgumentParser:
    """Alias retrocompatible de `build_init_parser`."""
    return build_init_parser()


def prompt_project_name(
    input_fn: InputFn = input,
    err_stream: TextIO = sys.stderr,
) -> str:
    """Solicita interactivamente un nombre válido de proyecto hasta recibir uno correcto."""
    while True:
        raw_name = input_fn("Nombre del proyecto: ")
        try:
            return validate_project_name(raw_name)
        except ValidationError as exc:
            print(f"Error: {exc}", file=err_stream)


def prompt_ide_selection(
    input_fn: InputFn = input,
    out_stream: TextIO = sys.stdout,
    err_stream: TextIO = sys.stderr,
) -> tuple[str, ...]:
    """Muestra el menú de IDEs/agentes y solicita una o varias opciones."""
    print(
        "\n¿Con qué IDE / agente vas a desarrollar? "
        "(puedes elegir varios separados por coma, ej. 1,2)",
        file=out_stream,
    )
    for index, key in enumerate(IDE_ORDER, start=1):
        profile = IDE_PROFILES[key]
        default_tag = " (por defecto)" if index == 1 else ""
        print(f"  {index}. {profile.display_name}{default_tag}", file=out_stream)

    prompt_text = f"Selecciona una o más opciones [1-{len(IDE_ORDER)}] (Enter = 1): "
    while True:
        raw_choice = input_fn(prompt_text)
        try:
            return validate_ides(raw_choice)
        except ValidationError as exc:
            print(f"Error: {exc}", file=err_stream)


def prompt_mcp_selection(
    input_fn: InputFn = input,
    out_stream: TextIO = sys.stdout,
    err_stream: TextIO = sys.stderr,
) -> tuple[str, ...]:
    """Muestra el catálogo opcional de servidores MCP para preconfigurar."""
    print(
        "\n¿Deseas preconfigurar servidores MCP? "
        "(separados por coma, ej. 1,3, o Enter para dejar solo el ejemplo deshabilitado)",
        file=out_stream,
    )
    for index, key in enumerate(MCP_ORDER, start=1):
        server = MCP_CATALOG[key]
        print(f"  {index}. {server.display_name} — {server.description}", file=out_stream)

    prompt_text = f"Selecciona MCPs [1-{len(MCP_ORDER)}] (Enter = ninguno): "
    while True:
        raw_choice = input_fn(prompt_text)
        try:
            return validate_mcps(raw_choice)
        except ValidationError as exc:
            print(f"Error: {exc}", file=err_stream)


def _run_init_command(
    args_list: list[str],
    input_fn: InputFn,
    out_stream: TextIO,
    err_stream: TextIO,
) -> int:
    """Ejecuta el flujo de creación de un proyecto SDD."""
    parser = build_init_parser()
    args = parser.parse_args(args_list)

    try:
        interactive_mode = args.project_name is None
        project_name = (
            args.project_name
            if not interactive_mode
            else prompt_project_name(input_fn=input_fn, err_stream=err_stream)
        )

        if args.ide is not None:
            selected_ides = validate_ides(args.ide)
        elif interactive_mode:
            selected_ides = prompt_ide_selection(
                input_fn=input_fn,
                out_stream=out_stream,
                err_stream=err_stream,
            )
        else:
            selected_ides = DEFAULT_IDES

        if args.mcp is not None:
            selected_mcps = validate_mcps(args.mcp)
        elif interactive_mode and ides_support_project_mcp(selected_ides):
            selected_mcps = prompt_mcp_selection(
                input_fn=input_fn,
                out_stream=out_stream,
                err_stream=err_stream,
            )
        else:
            selected_mcps = DEFAULT_MCPS

        config = ScaffoldConfig(
            project_name=project_name,
            base_dir=args.output,
            src_dir=args.src_dir,
            ides=selected_ides,
            mcps=selected_mcps,
            preset=args.preset,
            init_git=args.git,
            templates_dir=args.templates_dir,
            overwrite=args.force,
        )
        result = create_sdd_project(config)
    except (KeyboardInterrupt, EOFError):
        print("\nOperación cancelada por el usuario.", file=err_stream)
        return 130
    except (ValidationError, ProjectExistsError, GitInitError, OSError) as exc:
        print(f"Error: {exc}", file=err_stream)
        return 1

    ide_names = ", ".join(IDE_PROFILES[key].display_name for key in selected_ides)
    print(
        f"\nScaffolding SDD creado correctamente en: {result.project_root.resolve()}",
        file=out_stream,
    )
    print(f"Entorno(s) configurado(s): {ide_names}", file=out_stream)
    if selected_mcps:
        mcp_names = ", ".join(MCP_CATALOG[key].display_name for key in selected_mcps)
        print(f"Servidores MCP preconfigurados: {mcp_names}", file=out_stream)
    if result.git_initialized:
        print("Repositorio Git inicializado correctamente.", file=out_stream)
    print("", file=out_stream)
    print(
        format_directory_tree(
            result.project_root,
            encoding=getattr(out_stream, "encoding", "utf-8"),
        ),
        file=out_stream,
    )
    return 0


def _run_add_spec_command(
    args_list: list[str],
    out_stream: TextIO,
    err_stream: TextIO,
) -> int:
    """Ejecuta el subcomando `add-spec` sobre un proyecto SDD existente."""
    parser = build_add_spec_parser()
    args = parser.parse_args(args_list)

    try:
        result = add_spec_iteration(
            project_root=args.project_path,
            title=args.title,
            src_dir=args.src_dir,
            preset=args.preset,
            templates_dir=args.templates_dir,
        )
    except (ValidationError, InvalidProjectError, OSError) as exc:
        print(f"Error: {exc}", file=err_stream)
        return 1

    print(
        f"\nNueva especificación '{result.spec_id}' creada en: {result.spec_dir}\n",
        file=out_stream,
    )
    print(
        format_directory_tree(
            result.spec_dir,
            encoding=getattr(out_stream, "encoding", "utf-8"),
        ),
        file=out_stream,
    )
    return 0


def _run_audit_command(
    command_name: str,
    args_list: list[str],
    out_stream: TextIO,
    err_stream: TextIO,
) -> int:
    """Ejecuta `status` (informativo) o `doctor` (falla con código 1 si hay faltantes)."""
    parser = build_audit_parser(command_name)
    args = parser.parse_args(args_list)

    try:
        audit = audit_sdd_project(args.project_path)
    except (InvalidProjectError, OSError) as exc:
        print(f"Error: {exc}", file=err_stream)
        return 1

    print(format_audit_report(audit), file=out_stream)
    if command_name == "doctor" and not audit.is_healthy:
        return 1
    return 0


def main(
    argv: Sequence[str] | None = None,
    input_fn: InputFn = input,
    out_stream: TextIO = sys.stdout,
    err_stream: TextIO = sys.stderr,
) -> int:
    """Punto de entrada principal del CLI."""
    raw_args = list(argv) if argv is not None else sys.argv[1:]

    if raw_args and raw_args[0] == "add-spec":
        return _run_add_spec_command(raw_args[1:], out_stream, err_stream)

    if raw_args and raw_args[0] in {"status", "doctor"}:
        return _run_audit_command(raw_args[0], raw_args[1:], out_stream, err_stream)

    if raw_args and raw_args[0] == "init":
        return _run_init_command(raw_args[1:], input_fn, out_stream, err_stream)

    return _run_init_command(raw_args, input_fn, out_stream, err_stream)
