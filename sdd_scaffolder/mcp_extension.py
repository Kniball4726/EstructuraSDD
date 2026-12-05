"""Servicio para fusionar servidores MCP en archivos nativos de un proyecto SDD existente."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

from .ide_profiles import IDE_PROFILES
from .mcp_catalog import MCP_SUPPORTED_IDES
from .mcp_merger import (
    merge_grok_mcp_toml,
    merge_mcp_servers_json,
    merge_opencode_mcp_json,
    merge_vscode_mcp_json,
)
from .project_discovery import (
    InvalidProjectError,
    detect_ides,
    resolve_existing_sdd_project,
)
from .validators import ValidationError, validate_ides, validate_mcps

_McpMerger = Callable[[str | None, tuple[str, ...]], str]

_MCP_IDE_TARGETS: Mapping[str, tuple[Path, _McpMerger]] = MappingProxyType(
    {
        "opencode": (Path("opencode.json"), merge_opencode_mcp_json),
        "claude-code": (
            Path(".mcp.json"),
            lambda content, mcps: merge_mcp_servers_json(content, mcps, label=".mcp.json"),
        ),
        "cursor": (
            Path(".cursor") / "mcp.json",
            lambda content, mcps: merge_mcp_servers_json(content, mcps, label=".cursor/mcp.json"),
        ),
        "vscode-copilot": (Path(".vscode") / "mcp.json", merge_vscode_mcp_json),
        "grok": (Path(".grok") / "config.toml", merge_grok_mcp_toml),
    }
)


@dataclass(frozen=True)
class McpAdditionResult:
    """Resultado de configurar servidores MCP en un proyecto SDD existente."""

    project_root: Path
    added_mcps: tuple[str, ...]
    target_ides: tuple[str, ...]
    updated_files: tuple[Path, ...]


def _resolve_mcp_target_ides(
    project_root: Path,
    ides: tuple[str, ...] | str | None,
) -> tuple[str, ...]:
    """Determina los IDEs compatibles con MCP que se actualizarán en el proyecto."""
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
            "Agrega primero uno con 'sdd-init add-ide' o indica '--ide opencode' (o claude-code/cursor/vscode-copilot/grok)."
        )
    return supported


def _update_mcp_file_for_ide(
    project_root: Path,
    ide_key: str,
    mcps: tuple[str, ...],
    *,
    dry_run: bool = False,
) -> Path:
    """Actualiza o crea (o simula con `dry_run`) la configuración MCP nativa del IDE."""
    spec = _MCP_IDE_TARGETS.get(ide_key)
    if spec is None:
        raise ValidationError(f"IDE '{ide_key}' no soporta configuración MCP de proyecto.")

    rel_path, merger = spec
    target = project_root / rel_path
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

    target_ides = _resolve_mcp_target_ides(resolved_root, ides)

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
