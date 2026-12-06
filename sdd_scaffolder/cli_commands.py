"""Fachada retrocompatible de handlers de comandos del CLI."""

from __future__ import annotations

from .cli_config_command import run_config_command
from .cli_extension_commands import run_add_ide_command, run_add_spec_command
from .cli_init_command import run_init_command
from .cli_inspect_commands import (
    run_audit_command,
    run_completion_command,
    run_list_command,
)
from .cli_mcp_commands import (
    run_add_mcp_command,
    run_remove_mcp_command,
    run_sync_mcp_command,
)

__all__ = [
    "run_add_ide_command",
    "run_add_mcp_command",
    "run_add_spec_command",
    "run_audit_command",
    "run_completion_command",
    "run_config_command",
    "run_init_command",
    "run_list_command",
    "run_remove_mcp_command",
    "run_sync_mcp_command",
]
