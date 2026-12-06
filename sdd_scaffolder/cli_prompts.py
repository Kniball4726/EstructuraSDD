"""Prompts interactivos de consola para la interfaz CLI de `sdd-init`."""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path
from typing import TextIO

from .app_types import APP_TYPE_ORDER, APP_TYPES, parse_app_type_selection
from .cli_style import CliStyler
from .ide_profiles import IDE_ORDER, IDE_PROFILES
from .mcp_catalog import MCP_CATALOG, MCP_ORDER
from .presets import PRESET_ORDER, PRESETS, parse_preset_selection
from .validators import (
    ValidationError,
    validate_ides,
    validate_mcps,
    validate_output_dir,
    validate_project_name,
)

InputFn = Callable[[str], str]


def prompt_project_name(
    input_fn: InputFn = input,
    err_stream: TextIO = sys.stderr,
    styler: CliStyler | None = None,
) -> str:
    """Solicita interactivamente un nombre válido de proyecto hasta recibir uno correcto."""
    style = styler or CliStyler(enabled=False)
    while True:
        raw_name = input_fn("Nombre del proyecto: ")
        try:
            return validate_project_name(raw_name)
        except ValidationError as exc:
            print(style.error(f"Error: {exc}"), file=err_stream)


def prompt_output_dir(
    input_fn: InputFn = input,
    out_stream: TextIO = sys.stdout,
    err_stream: TextIO = sys.stderr,
    styler: CliStyler | None = None,
    default_dir: Path | None = None,
) -> Path:
    """Solicita la carpeta destino donde se creará el proyecto (Enter = valor por defecto)."""
    style = styler or CliStyler(enabled=False)
    effective_default = default_dir if default_dir is not None else Path.cwd()
    print(
        style.bold("\n¿Dónde deseas crear el proyecto?")
        + style.dim(" (escribe una ruta, arrastra una carpeta o pulsa Enter)"),
        file=out_stream,
    )
    prompt_text = f"Carpeta destino (Enter = {effective_default}): "
    while True:
        raw_path = input_fn(prompt_text)
        if not raw_path.strip():
            return effective_default
        try:
            return validate_output_dir(raw_path)
        except ValidationError as exc:
            print(style.error(f"Error: {exc}"), file=err_stream)


def prompt_ide_selection(
    input_fn: InputFn = input,
    out_stream: TextIO = sys.stdout,
    err_stream: TextIO = sys.stderr,
    styler: CliStyler | None = None,
    default_ides: tuple[str, ...] | None = None,
) -> tuple[str, ...]:
    """Muestra el menú de IDEs/agentes y solicita una o varias opciones."""
    style = styler or CliStyler(enabled=False)
    effective_default = default_ides or (IDE_ORDER[0],)
    default_label = ",".join(effective_default) if default_ides else "1"
    print(
        style.bold(
            "\n¿Con qué IDE / agente vas a desarrollar? "
            "(puedes elegir varios separados por coma, ej. 1,2)"
        ),
        file=out_stream,
    )
    for index, key in enumerate(IDE_ORDER, start=1):
        profile = IDE_PROFILES[key]
        default_tag = style.dim(" (por defecto)") if key in effective_default else ""
        print(f"  {index}. {profile.display_name}{default_tag}", file=out_stream)

    prompt_text = f"Selecciona una o más opciones [1-{len(IDE_ORDER)}] (Enter = {default_label}): "
    while True:
        raw_choice = input_fn(prompt_text)
        if not raw_choice.strip() and default_ides is not None:
            return default_ides
        try:
            return validate_ides(raw_choice)
        except ValidationError as exc:
            print(style.error(f"Error: {exc}"), file=err_stream)


def prompt_mcp_selection(
    input_fn: InputFn = input,
    out_stream: TextIO = sys.stdout,
    err_stream: TextIO = sys.stderr,
    styler: CliStyler | None = None,
    default_mcps: tuple[str, ...] | None = None,
) -> tuple[str, ...]:
    """Muestra el catálogo opcional de servidores MCP para preconfigurar."""
    style = styler or CliStyler(enabled=False)
    default_label = ",".join(default_mcps) if default_mcps else "ninguno"
    print(
        style.bold(
            "\n¿Deseas preconfigurar servidores MCP? "
            "(separados por coma, ej. 1,3, o Enter para usar el valor por defecto)"
        ),
        file=out_stream,
    )
    for index, key in enumerate(MCP_ORDER, start=1):
        server = MCP_CATALOG[key]
        default_tag = style.dim(" (por defecto)") if default_mcps and key in default_mcps else ""
        print(f"  {index}. {server.display_name} - {server.description}{default_tag}", file=out_stream)

    prompt_text = f"Selecciona MCPs [1-{len(MCP_ORDER)}] (Enter = {default_label}): "
    while True:
        raw_choice = input_fn(prompt_text)
        if not raw_choice.strip() and default_mcps is not None:
            return default_mcps
        try:
            return validate_mcps(raw_choice)
        except ValidationError as exc:
            print(style.error(f"Error: {exc}"), file=err_stream)


def prompt_app_type_selection(
    input_fn: InputFn = input,
    out_stream: TextIO = sys.stdout,
    err_stream: TextIO = sys.stderr,
    styler: CliStyler | None = None,
    default_app_type: str | None = None,
) -> str:
    """Muestra los tipos de desarrollo disponibles y devuelve el elegido."""
    style = styler or CliStyler(enabled=False)
    effective_default = default_app_type or APP_TYPE_ORDER[0]
    default_label = effective_default if default_app_type else "1"
    print(style.bold("\n¿Qué tipo de desarrollo vas a construir?"), file=out_stream)
    for index, key in enumerate(APP_TYPE_ORDER, start=1):
        profile = APP_TYPES[key]
        default_tag = style.dim(" (por defecto)") if key == effective_default else ""
        print(
            f"  {index}. {key} - {profile.display_name}: {profile.description}{default_tag}",
            file=out_stream,
        )

    prompt_text = f"Selecciona tipo [1-{len(APP_TYPE_ORDER)}] (Enter = {default_label}): "
    while True:
        raw_choice = input_fn(prompt_text)
        if not raw_choice.strip() and default_app_type is not None:
            return default_app_type
        try:
            return parse_app_type_selection(raw_choice)
        except ValueError as exc:
            print(style.error(f"Error: {exc}"), file=err_stream)


def prompt_preset_selection(
    input_fn: InputFn = input,
    out_stream: TextIO = sys.stdout,
    err_stream: TextIO = sys.stderr,
    styler: CliStyler | None = None,
    default_preset: str | None = None,
) -> str:
    """Muestra los perfiles de stack disponibles y devuelve el elegido."""
    style = styler or CliStyler(enabled=False)
    effective_default = default_preset or PRESET_ORDER[0]
    default_label = effective_default if default_preset else "1"
    print(style.bold("\n¿Qué perfil de stack prefieres para constitution.md y .gitignore?"), file=out_stream)
    for index, key in enumerate(PRESET_ORDER, start=1):
        preset = PRESETS[key]
        default_tag = style.dim(" (por defecto)") if key == effective_default else ""
        print(f"  {index}. {key} - {preset.runtime_stack}{default_tag}", file=out_stream)

    prompt_text = f"Selecciona perfil [1-{len(PRESET_ORDER)}] (Enter = {default_label}): "
    while True:
        raw_choice = input_fn(prompt_text)
        if not raw_choice.strip() and default_preset is not None:
            return default_preset
        try:
            return parse_preset_selection(raw_choice)
        except ValueError as exc:
            print(style.error(f"Error: {exc}"), file=err_stream)


def prompt_exit_pause(
    input_fn: InputFn = input,
    styler: CliStyler | None = None,
) -> None:
    """Espera a que el usuario presione Enter antes de cerrar la consola en modo interactivo."""
    style = styler or CliStyler(enabled=False)
    try:
        input_fn(style.dim("\nPresiona Enter para salir... "))
    except (EOFError, KeyboardInterrupt, StopIteration):
        return
