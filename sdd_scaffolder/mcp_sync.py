"""Servicios de mantenimiento de MCPs en proyectos SDD (`remove-mcp` y `sync-mcp`)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

from .mcp_catalog import MCP_ORDER, MCP_SUPPORTED_IDES
from .mcp_extension import add_mcps_to_project
from .mcp_ops import (
    extract_catalog_mcps_from_grok_toml,
    extract_catalog_mcps_from_json,
    remove_mcps_from_grok_toml,
    remove_mcps_from_json,
)
from .project_discovery import InvalidProjectError, detect_ides, resolve_existing_sdd_project
from .validators import ValidationError, validate_ides

_IDE_MCP_SPECS: Mapping[str, tuple[Path, str | None]] = MappingProxyType(
    {
        "opencode": (Path("opencode.json"), "mcp"),
        "claude-code": (Path(".mcp.json"), "mcpServers"),
        "cursor": (Path(".cursor") / "mcp.json", "mcpServers"),
        "vscode-copilot": (Path(".vscode") / "mcp.json", "servers"),
        "grok": (Path(".grok") / "config.toml", None),
    }
)


@dataclass(frozen=True)
class McpRemovalResult:
    """Resultado de eliminar servidores MCP de un proyecto SDD existente."""

    project_root: Path
    removed_mcps: tuple[str, ...]
    target_ides: tuple[str, ...]
    updated_files: tuple[Path, ...]


@dataclass(frozen=True)
class McpSyncResult:
    """Resultado de sincronizar servidores MCP entre todos los IDEs de un proyecto."""

    project_root: Path
    synced_mcps: tuple[str, ...]
    target_ides: tuple[str, ...]
    updated_files: tuple[Path, ...]


def _parse_removal_keys(raw: tuple[str, ...] | str) -> tuple[str, ...]:
    """Parsea nombres/números de MCP a eliminar (permite también servidores personalizados)."""
    text = ",".join(raw) if isinstance(raw, tuple) else raw
    cleaned = text.strip()
    if not cleaned:
        raise ValidationError(
            "Debes indicar al menos un servidor MCP a eliminar (p. ej. 'github,postgres')."
        )
    if cleaned.lower() in {"all", "todos", "*"}:
        return MCP_ORDER

    keys: list[str] = []
    seen: set[str] = set()
    for token in (part.strip() for part in cleaned.split(",") if part.strip()):
        if token.isdigit():
            index = int(token) - 1
            if not (0 <= index < len(MCP_ORDER)):
                raise ValidationError(
                    f"Opción MCP '{token}' fuera de rango. Elige entre 1 y {len(MCP_ORDER)}."
                )
            key = MCP_ORDER[index]
        else:
            key = token
        if key not in seen:
            seen.add(key)
            keys.append(key)

    if not keys:
        raise ValidationError("Debes indicar al menos un servidor MCP a eliminar.")
    return tuple(keys)


def _resolve_target_ides(
    project_root: Path,
    ides: tuple[str, ...] | str | None,
) -> tuple[str, ...]:
    if ides is not None:
        selected = validate_ides(ides)
        supported = tuple(ide for ide in selected if ide in MCP_SUPPORTED_IDES)
        if not supported:
            raise ValidationError(
                "Ninguno de los IDEs indicados gestiona configuración MCP a nivel de proyecto."
            )
        return supported

    detected = detect_ides(project_root)
    supported = tuple(ide for ide in detected if ide in MCP_SUPPORTED_IDES)
    if not supported:
        raise InvalidProjectError(
            "No se detectó ningún IDE compatible con configuración MCP en este proyecto."
        )
    return supported


def remove_mcps_from_project(
    project_root: Path,
    mcps: tuple[str, ...] | str,
    ides: tuple[str, ...] | str | None = None,
    *,
    dry_run: bool = False,
) -> McpRemovalResult:
    """Elimina uno o más servidores MCP de las configuraciones nativas de los IDEs."""
    resolved_root = resolve_existing_sdd_project(project_root)
    keys = _parse_removal_keys(mcps)
    target_ides = _resolve_target_ides(resolved_root, ides)

    updated_files: list[Path] = []
    removed_union: list[str] = []

    try:
        for ide_key in target_ides:
            rel_path, json_section = _IDE_MCP_SPECS[ide_key]
            target = resolved_root / rel_path
            if not target.is_file():
                continue
            existing = target.read_text(encoding="utf-8")
            if json_section is not None:
                updated_content, removed = remove_mcps_from_json(
                    existing,
                    keys,
                    section_key=json_section,
                    label=rel_path.as_posix(),
                )
            else:
                updated_content, removed = remove_mcps_from_grok_toml(existing, keys)

            if removed:
                if not dry_run:
                    target.write_text(updated_content, encoding="utf-8")
                updated_files.append(target)
                for key in removed:
                    if key not in removed_union:
                        removed_union.append(key)
    except ValueError as exc:
        raise ValidationError(str(exc)) from exc

    return McpRemovalResult(
        project_root=resolved_root,
        removed_mcps=tuple(removed_union),
        target_ides=target_ides,
        updated_files=tuple(updated_files),
    )


def sync_mcps_across_ides(
    project_root: Path,
    ides: tuple[str, ...] | str | None = None,
    *,
    dry_run: bool = False,
) -> McpSyncResult:
    """Recopila la unión de MCPs activos en todos los IDEs del proyecto y los sincroniza."""
    resolved_root = resolve_existing_sdd_project(project_root)
    target_ides = _resolve_target_ides(resolved_root, ides)

    discovered: list[str] = []
    try:
        for ide_key in target_ides:
            rel_path, json_section = _IDE_MCP_SPECS[ide_key]
            target = resolved_root / rel_path
            if not target.is_file():
                continue
            content = target.read_text(encoding="utf-8")
            found = (
                extract_catalog_mcps_from_json(
                    content, section_key=json_section, label=rel_path.as_posix()
                )
                if json_section is not None
                else extract_catalog_mcps_from_grok_toml(content)
            )
            for key in found:
                if key not in discovered:
                    discovered.append(key)
    except ValueError as exc:
        raise ValidationError(str(exc)) from exc

    if not discovered:
        return McpSyncResult(
            project_root=resolved_root,
            synced_mcps=(),
            target_ides=target_ides,
            updated_files=(),
        )

    ordered_mcps = tuple(key for key in MCP_ORDER if key in discovered)
    add_result = add_mcps_to_project(
        project_root=resolved_root,
        mcps=ordered_mcps,
        ides=target_ides,
        dry_run=dry_run,
    )
    return McpSyncResult(
        project_root=resolved_root,
        synced_mcps=ordered_mcps,
        target_ides=target_ides,
        updated_files=add_result.updated_files,
    )
