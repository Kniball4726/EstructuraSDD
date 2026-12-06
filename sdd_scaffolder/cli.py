"""Punto de entrada y enrutamiento del CLI de `sdd-init`."""

from __future__ import annotations

import sys
from collections.abc import Sequence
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


def _extract_leading_no_color(raw_args: list[str]) -> tuple[list[str], bool]:
    """Extrae un flag `--no-color` colocado antes del subcomando."""
    if raw_args and raw_args[0] == "--no-color":
        return raw_args[1:], True
    return raw_args, False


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

    if args and args[0] == "list":
        return run_list_command(args[1:], out_stream, force_no_color=force_no_color)

    if args and args[0] == "config":
        return run_config_command(
            args[1:], out_stream, err_stream, force_no_color=force_no_color
        )

    if args and args[0] == "completion":
        return run_completion_command(
            args[1:], out_stream, err_stream, force_no_color=force_no_color
        )

    if args and args[0] == "add-spec":
        return run_add_spec_command(
            args[1:], out_stream, err_stream, force_no_color=force_no_color
        )

    if args and args[0] == "add-ide":
        return run_add_ide_command(
            args[1:], input_fn, out_stream, err_stream, force_no_color=force_no_color
        )

    if args and args[0] == "add-mcp":
        return run_add_mcp_command(
            args[1:], input_fn, out_stream, err_stream, force_no_color=force_no_color
        )

    if args and args[0] == "remove-mcp":
        return run_remove_mcp_command(
            args[1:], out_stream, err_stream, force_no_color=force_no_color
        )

    if args and args[0] == "sync-mcp":
        return run_sync_mcp_command(
            args[1:], out_stream, err_stream, force_no_color=force_no_color
        )

    if args and args[0] in {"status", "doctor"}:
        return run_audit_command(
            args[0], args[1:], out_stream, err_stream, force_no_color=force_no_color
        )

    if args and args[0] == "init":
        return run_init_command(
            args[1:], input_fn, out_stream, err_stream, force_no_color=force_no_color
        )

    if (
        len(args) >= 2
        and not args[0].startswith("-")
        and not args[1].startswith("-")
    ):
        closest = find_closest_match(args[0], KNOWN_SUBCOMMANDS)
        if closest is not None:
            err_style = CliStyler(resolve_color_enabled(err_stream, no_color=force_no_color))
            print(
                err_style.error(
                    f"Error: Subcomando '{args[0]}' no reconocido. ¿Quisiste decir '{closest}'?"
                ),
                file=err_stream,
            )
            return 2

    return run_init_command(
        args, input_fn, out_stream, err_stream, force_no_color=force_no_color
    )
