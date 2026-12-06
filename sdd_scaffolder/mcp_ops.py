"""Transformaciones puras de extracción y eliminación de servidores MCP por formato."""

from __future__ import annotations

import json
import re
import tomllib

from .mcp_catalog import MCP_CATALOG

_EXAMPLE_KEY = "filesystem-ejemplo"
_TOML_HEADER_RE = re.compile(r"^\s*\[([^\]]+)\]\s*(?:#.*)?$")


def _load_json_dict(content: str, label: str) -> dict[str, object]:
    try:
        parsed = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError(f"El archivo '{label}' no contiene JSON válido: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError(f"El archivo '{label}' debe contener un objeto JSON en la raíz.")
    return parsed


def extract_catalog_mcps_from_json(
    content: str,
    *,
    section_key: str,
    label: str,
) -> tuple[str, ...]:
    """Extrae las claves del catálogo MCP activas en un archivo JSON de IDE."""
    payload = _load_json_dict(content, label)
    section = payload.get(section_key)
    if not isinstance(section, dict):
        return ()

    found: list[str] = []
    for key, value in section.items():
        if key == _EXAMPLE_KEY or key not in MCP_CATALOG:
            continue
        if isinstance(value, dict):
            if value.get("enabled") is False or value.get("disabled") is True:
                continue
        found.append(key)
    return tuple(found)


def extract_catalog_mcps_from_grok_toml(content: str) -> tuple[str, ...]:
    """Extrae las claves del catálogo MCP presentes en `.grok/config.toml`."""
    try:
        parsed = tomllib.loads(content)
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"El archivo '.grok/config.toml' no contiene TOML válido: {exc}") from exc

    mcp_table = parsed.get("mcp")
    if not isinstance(mcp_table, dict):
        return ()
    servers = mcp_table.get("servers")
    if not isinstance(servers, dict):
        return ()
    return tuple(key for key in servers if key in MCP_CATALOG)


def remove_mcps_from_json(
    content: str,
    keys_to_remove: tuple[str, ...],
    *,
    section_key: str,
    label: str,
) -> tuple[str, tuple[str, ...]]:
    """Elimina servidores MCP de una sección JSON y devuelve `(nuevo_contenido, eliminados)`."""
    payload = _load_json_dict(content, label)
    section = payload.get(section_key)
    if not isinstance(section, dict):
        return content, ()

    removed: list[str] = []
    for key in keys_to_remove:
        if key in section:
            del section[key]
            removed.append(key)

    if not removed:
        return content, ()
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n", tuple(removed)


def remove_mcps_from_grok_toml(
    content: str,
    keys_to_remove: tuple[str, ...],
) -> tuple[str, tuple[str, ...]]:
    """Elimina bloques `[mcp.servers.<key>]` y `.env` en `.grok/config.toml`."""
    try:
        tomllib.loads(content)
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"El archivo '.grok/config.toml' no contiene TOML válido: {exc}") from exc

    target_set = set(keys_to_remove)
    kept_lines: list[str] = []
    removed: list[str] = []
    skipping = False

    for line in content.splitlines():
        match = _TOML_HEADER_RE.match(line)
        if match:
            header = match.group(1).strip()
            matched_key: str | None = None
            for key in target_set:
                if header == f"mcp.servers.{key}" or header == f"mcp.servers.{key}.env":
                    matched_key = key
                    break
            if matched_key is not None:
                skipping = True
                if matched_key not in removed:
                    removed.append(matched_key)
                continue
            skipping = False

        if not skipping:
            kept_lines.append(line)

    if not removed:
        return content, ()

    cleaned = "\n".join(kept_lines).strip()
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned) + "\n"
    # Validar que el TOML resultante siga siendo 100% válido
    tomllib.loads(cleaned)
    return cleaned, tuple(removed)
