"""Fachada retrocompatible de servicios de extensión y sincronización SDD."""

from __future__ import annotations

from .ide_extension import IdeAdditionResult, add_ides_to_project
from .mcp_extension import McpAdditionResult, add_mcps_to_project
from .mcp_sync import (
    McpRemovalResult,
    McpSyncResult,
    remove_mcps_from_project,
    sync_mcps_across_ides,
)

__all__ = [
    "IdeAdditionResult",
    "McpAdditionResult",
    "McpRemovalResult",
    "McpSyncResult",
    "add_ides_to_project",
    "add_mcps_to_project",
    "remove_mcps_from_project",
    "sync_mcps_across_ides",
]
