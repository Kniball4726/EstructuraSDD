"""Renderizadores puros de configuración MCP nativa por formato de IDE."""

from __future__ import annotations

import json

from .mcp_catalog import MCP_CATALOG


def render_opencode_mcp_json(mcps: tuple[str, ...] = ()) -> str:
    """Genera `opencode.json` con los MCPs elegidos o el ejemplo deshabilitado por defecto."""
    if not mcps:
        mcp_entries: dict[str, object] = {
            "filesystem-ejemplo": {
                "type": "local",
                "command": [
                    "npx",
                    "-y",
                    "@modelcontextprotocol/server-filesystem",
                    ".",
                ],
                "environment": {},
                "enabled": False,
            }
        }
    else:
        mcp_entries = {}
        for key in mcps:
            server = MCP_CATALOG[key]
            mcp_entries[server.key] = {
                "type": "local",
                "command": [server.command, *server.args],
                "environment": dict(server.env),
                "enabled": True,
            }

    payload = {
        "$schema": "https://opencode.ai/config.json",
        "mcp": mcp_entries,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def render_mcp_servers_config_json(mcps: tuple[str, ...] = ()) -> str:
    """Genera JSON estándar `mcpServers` para Claude Code (`.mcp.json`) y Cursor."""
    if not mcps:
        servers: dict[str, object] = {
            "filesystem-ejemplo": {
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", "."],
                "disabled": True,
            }
        }
    else:
        servers = {}
        for key in mcps:
            server = MCP_CATALOG[key]
            entry: dict[str, object] = {
                "command": server.command,
                "args": list(server.args),
            }
            if server.env:
                entry["env"] = dict(server.env)
            servers[server.key] = entry

    return json.dumps({"mcpServers": servers}, indent=2, ensure_ascii=False) + "\n"


def render_vscode_mcp_config_json(mcps: tuple[str, ...] = ()) -> str:
    """Genera `.vscode/mcp.json` en formato nativo de VS Code."""
    if not mcps:
        servers: dict[str, object] = {
            "filesystem-ejemplo": {
                "type": "stdio",
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", "."],
            }
        }
    else:
        servers = {}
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

    return json.dumps({"servers": servers}, indent=2, ensure_ascii=False) + "\n"


def render_grok_mcp_toml_section(mcps: tuple[str, ...] = ()) -> str:
    """Genera los bloques TOML `[mcp.servers.<key>]` para `.grok/config.toml`."""
    if not mcps:
        return (
            "# Ejemplo de servidor MCP local (descomenta y ajusta para habilitarlo)\n"
            "# [mcp.servers.filesystem]\n"
            '# command = "npx"\n'
            '# args = ["-y", "@modelcontextprotocol/server-filesystem", "."]\n'
        )

    blocks: list[str] = []
    for key in mcps:
        server = MCP_CATALOG[key]
        args_toml = ", ".join(json.dumps(arg) for arg in server.args)
        lines = [
            f"[mcp.servers.{server.key}]",
            f"command = {json.dumps(server.command)}",
            f"args = [{args_toml}]",
        ]
        if server.env:
            lines.append(f"[mcp.servers.{server.key}.env]")
            for env_key, env_val in server.env.items():
                lines.append(f"{env_key} = {json.dumps(env_val)}")
        blocks.append("\n".join(lines))

    return "\n\n".join(blocks) + "\n"
