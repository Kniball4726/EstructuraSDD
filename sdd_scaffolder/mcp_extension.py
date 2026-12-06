"""Servicio para fusionar servidores MCP en archivos nativos de un proyecto SDD existente."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

from .mcp_merger import (
    merge_grok_mcp_toml,
    merge_mcp_servers_json,
    merge_opencode_mcp_json,
    merge_vscode_mcp_json,
)
from .mcp_targets import MCP_IDE_TARGETS, resolve_mcp_target_ides
from .project_discovery import resolve_existing_sdd_project
from .validators import ValidationError, validate_mcps

_McpMerger = Callable[[str | None, tuple[str, ...]], str]

_MCP_IDE_MERGERS: Mapping[str, _McpMerger] = MappingProxyType(
    {
        "opencode": merge_opencode_mcp_json,
        "claude-code": lambda content, mcps: merge_mcp_servers_json(
            content, mcps, label=".mcp.json"
        ),
        "cursor": lambda content, mcps: merge_mcp_servers_json(
            content, mcps, label=".cursor/mcp.json"
        ),
        "vscode-copilot": merge_vscode_mcp_json,
        "grok": merge_grok_mcp_toml,
    }
)


@dataclass(frozen=True)
class McpAdditionResult:
    """Resultado de configurar servidores MCP en un proyecto SDD existente."""

    project_root: Path
    added_mcps: tuple[str, ...]
    target_ides: tuple[str, ...]
    updated_files: tuple[Path, ...]


def _update_mcp_file_for_ide(
    project_root: Path,
    ide_key: str,
    mcps: tuple[str, ...],
    *,
    dry_run: bool = False,
) -> Path:
    """Actualiza o crea (o simula con `dry_run`) la configuración MCP nativa del IDE."""
    target_spec = MCP_IDE_TARGETS.get(ide_key)
    merger = _MCP_IDE_MERGERS.get(ide_key)
    if target_spec is None or merger is None:
        raise ValidationError(f"IDE '{ide_key}' no soporta configuración MCP de proyecto.")

    target = project_root / target_spec.rel_path
    existing = target.read_text(encoding="utf-8") if target.is_file() else None
    merged = merger(existing, mcps)

    if not dry_run:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(merged, encoding="utf-8")
    return target


def add_mcps_to_project(
    project_root: Path,
    mcps: tuple[str, ...] | str,
    ides: tuple[str, ...] | str | None = None,
    *,
    dry_run: bool = False,
) -> McpAdditionResult:
    """Fusiona uno o más servidores MCP en la configuración nativa de los IDEs del proyecto."""
    resolved_root = resolve_existing_sdd_project(project_root)
    validated_mcps = validate_mcps(mcps)
    if not validated_mcps:
        raise ValidationError(
            "Debes especificar al menos un servidor MCP válido (p. ej. 'filesystem,context7' o 'all')."
        )

    target_ides = resolve_mcp_target_ides(resolved_root, ides)

    updated_files: list[Path] = []
    try:
        for ide_key in target_ides:
            updated_files.append(
                _update_mcp_file_for_ide(resolved_root, ide_key, validated_mcps, dry_run=dry_run)
            )
    except ValueError as exc:
        raise ValidationError(str(exc)) from exc

    return McpAdditionResult(
        project_root=resolved_root,
        added_mcps=validated_mcps,
        target_ides=target_ides,
        updated_files=tuple(updated_files),
    )
