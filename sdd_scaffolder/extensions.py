"""Fachada retrocompatible de servicios de extensión de proyectos SDD (`add-ide` / `add-mcp`)."""

from __future__ import annotations

from .ide_extension import IdeAdditionResult, add_ides_to_project
from .mcp_extension import McpAdditionResult, add_mcps_to_project

__all__ = [
    "IdeAdditionResult",
    "McpAdditionResult",
    "add_ides_to_project",
    "add_mcps_to_project",
]
