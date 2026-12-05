"""Funciones puras para fusionar servidores MCP en archivos de configuración existentes."""

from __future__ import annotations

import json
import tomllib
from collections.abc import Mapping

from .mcp_catalog import MCP_CATALOG
from .mcp_renderers import (
    render_grok_mcp_toml_section,
    render_mcp_servers_config_json,
    render_opencode_mcp_json,
    render_vscode_mcp_config_json,
)

_EXAMPLE_KEY = "filesystem-ejemplo"


def _load_json_object(content: str, label: str) -> dict[str, object]:
    """Parsea un archivo JSON existente asegurando que su raíz sea un objeto."""
    try:
        parsed = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError(f"El archivo '{label}' no contiene JSON válido: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError(f"El archivo '{label}' debe contener un objeto JSON en la raíz.")
    return parsed


def _get_or_init_section(payload: dict[str, object], key: str, label: str) -> dict[str, object]:
    """Obtiene o inicializa un sub-objeto dentro de un diccionario JSON."""
    section = payload.get(key)
    if section is None:
        new_section: dict[str, object] = {}
        payload[key] = new_section
        return new_section
    if not isinstance(section, dict):
        raise ValueError(f"La clave '{key}' en '{label}' debe ser un objeto JSON.")
    return section


def _remove_untouched_example(
    section: dict[str, object],
    *,
    expected_flag: tuple[str, bool] | None = None,
) -> None:
    """Elimina el servidor de ejemplo inicial cuando se agregan servidores reales."""
    example = section.get(_EXAMPLE_KEY)
    if not isinstance(example, dict):
        return
    if expected_flag is not None:
        flag_key, flag_value = expected_flag
        if example.get(flag_key) is not flag_value:
            return
    del section[_EXAMPLE_KEY]


def merge_opencode_mcp_json(existing_content: str | None, mcps: tuple[str, ...]) -> str:
    """Fusiona servidores MCP en `opencode.json` preservando entradas previas."""
    if not existing_content or not existing_content.strip():
        return render_opencode_mcp_json(mcps)

    payload = _load_json_object(existing_content, "opencode.json")
    payload.setdefault("$schema", "https://opencode.ai/config.json")
    mcp_section = _get_or_init_section(payload, "mcp", "opencode.json")

    if mcps:
        _remove_untouched_example(mcp_section, expected_flag=("enabled", False))

    for key in mcps:
        server = MCP_CATALOG[key]
        mcp_section[server.key] = {
            "type": "local",
            "command": [server.command, *server.args],
            "environment": dict(server.env),
            "enabled": True,
        }

    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def merge_mcp_servers_json(
    existing_content: str | None,
    mcps: tuple[str, ...],
    *,
    label: str = ".mcp.json",
) -> str:
    """Fusiona servidores MCP en formato estándar `mcpServers` (Claude Code / Cursor)."""
    if not existing_content or not existing_content.strip():
        return render_mcp_servers_config_json(mcps)

    payload = _load_json_object(existing_content, label)
    servers = _get_or_init_section(payload, "mcpServers", label)

    if mcps:
        _remove_untouched_example(servers, expected_flag=("disabled", True))

    for key in mcps:
        server = MCP_CATALOG[key]
        entry: dict[str, object] = {
            "command": server.command,
            "args": list(server.args),
        }
        if server.env:
            entry["env"] = dict(server.env)
        servers[server.key] = entry

    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def merge_vscode_mcp_json(existing_content: str | None, mcps: tuple[str, ...]) -> str:
    """Fusiona servidores MCP en `.vscode/mcp.json` preservando servidores existentes."""
    if not existing_content or not existing_content.strip():
        return render_vscode_mcp_config_json(mcps)

    payload = _load_json_object(existing_content, ".vscode/mcp.json")
    servers = _get_or_init_section(payload, "servers", ".vscode/mcp.json")

    if mcps:
        _remove_untouched_example(servers)

    for key in mcps:
        server = MCP_CATALOG[key]
        entry: dict[str, object] = {
            "type": "stdio",
            "command": server.command,
            "args": list(server.args),
        }
        if server.env:
            entry["env"] = dict(server.env)
        servers[server.key] = entry

    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def merge_grok_mcp_toml(existing_content: str | None, mcps: tuple[str, ...]) -> str:
    """Agrega bloques `[mcp.servers.<key>]` faltantes en `.grok/config.toml`."""
    if not existing_content or not existing_content.strip():
        return render_grok_mcp_toml_section(mcps)

    try:
        parsed = tomllib.loads(existing_content)
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"El archivo '.grok/config.toml' no contiene TOML válido: {exc}") from exc

    existing_servers: Mapping[str, object] = {}
    mcp_table = parsed.get("mcp")
    if isinstance(mcp_table, dict):
        servers_table = mcp_table.get("servers")
        if isinstance(servers_table, dict):
            existing_servers = servers_table

    missing_mcps = tuple(key for key in mcps if key not in existing_servers)
    if not missing_mcps:
        return existing_content if existing_content.endswith("\n") else existing_content + "\n"

    addition = render_grok_mcp_toml_section(missing_mcps)
    base = existing_content.rstrip("\n")
    return f"{base}\n\n{addition}"
