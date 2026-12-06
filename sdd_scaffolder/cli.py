"""Punto de entrada y enrutamiento del CLI de `sdd-init`."""

from __future__ import annotations

import sys
from collections.abc import Callable, Sequence
from typing import TextIO

from ._version import __version__
from .cli_commands import (
    run_add_ide_command,
    run_add_mcp_command,
    run_add_spec_command,
    run_audit_command,
    run_completion_command,
    run_config_command,
    run_init_command,
    run_list_command,
    run_remove_mcp_command,
    run_sync_mcp_command,
)
from .cli_parsers import (
    build_add_ide_parser,
    build_add_mcp_parser,
    build_add_spec_parser,
    build_audit_parser,
    build_completion_parser,
    build_config_parser,
    build_init_parser,
    build_list_parser,
    build_parser,
    build_remove_mcp_parser,
    build_sync_mcp_parser,
)
from .cli_prompts import (
    InputFn,
    prompt_app_type_selection,
    prompt_exit_pause,
    prompt_ide_selection,
    prompt_mcp_selection,
    prompt_output_dir,
    prompt_preset_selection,
    prompt_project_name,
)
from .cli_style import CliStyler, resolve_color_enabled
from .suggestions import find_closest_match

KNOWN_SUBCOMMANDS: tuple[str, ...] = (
    "init",
    "list",
    "config",
    "add-spec",
    "add-ide",
    "add-mcp",
    "remove-mcp",
    "sync-mcp",
    "status",
    "doctor",
    "completion",
)

__all__ = [
    "KNOWN_SUBCOMMANDS",
    "InputFn",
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
    "main",
    "prompt_app_type_selection",
    "prompt_exit_pause",
    "prompt_ide_selection",
    "prompt_mcp_selection",
    "prompt_output_dir",
    "prompt_preset_selection",
    "prompt_project_name",
]

_SubcommandHandler = Callable[[list[str], InputFn, TextIO, TextIO, bool], int]

_SUBCOMMAND_DISPATCH: dict[str, _SubcommandHandler] = {
    "list": lambda rest, _in, out, _err, nc: run_list_command(rest, out, force_no_color=nc),
    "config": lambda rest, _in, out, err, nc: run_config_command(
        rest, out, err, force_no_color=nc
    ),
    "completion": lambda rest, _in, out, err, nc: run_completion_command(
        rest, out, err, force_no_color=nc
    ),
    "add-spec": lambda rest, _in, out, err, nc: run_add_spec_command(
        rest, out, err, force_no_color=nc
    ),
    "add-ide": lambda rest, inp, out, err, nc: run_add_ide_command(
        rest, inp, out, err, force_no_color=nc
    ),
    "add-mcp": lambda rest, inp, out, err, nc: run_add_mcp_command(
        rest, inp, out, err, force_no_color=nc
    ),
    "remove-mcp": lambda rest, _in, out, err, nc: run_remove_mcp_command(
        rest, out, err, force_no_color=nc
    ),
    "sync-mcp": lambda rest, _in, out, err, nc: run_sync_mcp_command(
        rest, out, err, force_no_color=nc
    ),
    "status": lambda rest, _in, out, err, nc: run_audit_command(
        "status", rest, out, err, force_no_color=nc
    ),
    "doctor": lambda rest, _in, out, err, nc: run_audit_command(
        "doctor", rest, out, err, force_no_color=nc
    ),
    "init": lambda rest, inp, out, err, nc: run_init_command(
        rest, inp, out, err, force_no_color=nc
    ),
}


def _extract_leading_no_color(raw_args: list[str]) -> tuple[list[str], bool]:
    """Extrae un flag `--no-color` colocado antes del subcomando."""
    if raw_args and raw_args[0] == "--no-color":
        return raw_args[1:], True
    return raw_args, False


def _detect_mistyped_subcommand(
    args: list[str],
    err_stream: TextIO,
    *,
    force_no_color: bool,
) -> int | None:
    """Devuelve código 2 con sugerencia si el usuario escribió mal un subcomando conocido."""
    if len(args) < 2 or args[0].startswith("-") or args[1].startswith("-"):
        return None
    closest = find_closest_match(args[0], KNOWN_SUBCOMMANDS)
    if closest is None:
        return None
    err_style = CliStyler(resolve_color_enabled(err_stream, no_color=force_no_color))
    print(
        err_style.error(
            f"Error: Subcomando '{args[0]}' no reconocido. ¿Quisiste decir '{closest}'?"
        ),
        file=err_stream,
    )
    return 2


def main(
    argv: Sequence[str] | None = None,
    input_fn: InputFn = input,
    out_stream: TextIO = sys.stdout,
    err_stream: TextIO = sys.stderr,
) -> int:
    """Punto de entrada principal del CLI."""
    raw_args = list(argv) if argv is not None else sys.argv[1:]
    args, force_no_color = _extract_leading_no_color(raw_args)

    if args and args[0] in {"-V", "--version"}:
        print(f"sdd-init {__version__}", file=out_stream)
        return 0

    if args and args[0] in _SUBCOMMAND_DISPATCH:
        return _SUBCOMMAND_DISPATCH[args[0]](
            args[1:], input_fn, out_stream, err_stream, force_no_color
        )

    typo_exit = _detect_mistyped_subcommand(args, err_stream, force_no_color=force_no_color)
    if typo_exit is not None:
        return typo_exit

    return run_init_command(
        args, input_fn, out_stream, err_stream, force_no_color=force_no_color
    )
