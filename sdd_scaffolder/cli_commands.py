"""Fachada retrocompatible de handlers de comandos del CLI."""

from __future__ import annotations

from .cli_extension_commands import (
    run_add_ide_command,
    run_add_mcp_command,
    run_add_spec_command,
)
from .cli_init_command import run_init_command
from .cli_inspect_commands import run_audit_command, run_list_command

__all__ = [
    "run_add_ide_command",
    "run_add_mcp_command",
    "run_add_spec_command",
    "run_audit_command",
    "run_init_command",
    "run_list_command",
]
