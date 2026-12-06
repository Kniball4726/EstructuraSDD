"""Definición única de destinos de archivos MCP por IDE y resolución de IDEs objetivo."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

from .ide_profiles import IDE_PROFILES
from .mcp_catalog import MCP_SUPPORTED_IDES
from .project_discovery import InvalidProjectError, detect_ides
from .validators import ValidationError, validate_ides


@dataclass(frozen=True)
class IdeMcpTarget:
    """Describe el archivo de configuración MCP nativo de un IDE soportado."""

    ide_key: str
    rel_path: Path
    json_section: str | None


MCP_IDE_TARGETS: Mapping[str, IdeMcpTarget] = MappingProxyType(
    {
        "opencode": IdeMcpTarget("opencode", Path("opencode.json"), "mcp"),
        "claude-code": IdeMcpTarget("claude-code", Path(".mcp.json"), "mcpServers"),
        "cursor": IdeMcpTarget("cursor", Path(".cursor") / "mcp.json", "mcpServers"),
        "vscode-copilot": IdeMcpTarget(
            "vscode-copilot", Path(".vscode") / "mcp.json", "servers"
        ),
        "grok": IdeMcpTarget("grok", Path(".grok") / "config.toml", None),
    }
)


def resolve_mcp_target_ides(
    project_root: Path,
    ides: tuple[str, ...] | str | None,
) -> tuple[str, ...]:
    """Determina los IDEs compatibles con configuración MCP sobre un proyecto SDD."""
    if ides is not None:
        selected = validate_ides(ides)
        supported = tuple(ide for ide in selected if ide in MCP_SUPPORTED_IDES)
        if not supported:
            supported_names = ", ".join(
                IDE_PROFILES[key].display_name for key in sorted(MCP_SUPPORTED_IDES)
            )
            raise ValidationError(
                "Ninguno de los IDEs indicados gestiona configuración MCP a nivel de proyecto. "
                f"IDEs compatibles: {supported_names}."
            )
        return supported

    detected = detect_ides(project_root)
    supported = tuple(ide for ide in detected if ide in MCP_SUPPORTED_IDES)
    if not supported:
        raise InvalidProjectError(
            "No se detectó ningún IDE compatible con configuración MCP de proyecto en esta carpeta. "
            "Agrega primero uno con 'sdd-init add-ide' o indica '--ide opencode' "
            "(o claude-code/cursor/vscode-copilot/grok)."
        )
    return supported
