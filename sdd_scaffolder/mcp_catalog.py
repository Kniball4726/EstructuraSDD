"""Catálogo de servidores MCP y renderizadores nativos por IDE/agente."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

_EMPTY_ENV: Mapping[str, str] = MappingProxyType({})


def _empty_env() -> Mapping[str, str]:
    """Devuelve un mapping vacío inmutable compatible con dataclasses en Python 3.11+."""
    return _EMPTY_ENV


@dataclass(frozen=True)
class McpServerDef:
    """Definición portable de un servidor MCP local (stdio)."""

    key: str
    display_name: str
    description: str
    command: str
    args: tuple[str, ...]
    env: Mapping[str, str] = field(default_factory=_empty_env)


DEFAULT_MCPS: tuple[str, ...] = ()

MCP_SUPPORTED_IDES: frozenset[str] = frozenset(
    {"opencode", "claude-code", "cursor", "vscode-copilot", "grok"}
)

MCP_ORDER: tuple[str, ...] = (
    "filesystem",
    "github",
    "context7",
    "memory",
    "sqlite",
    "postgres",
)

MCP_CATALOG: Mapping[str, McpServerDef] = MappingProxyType(
    {
        "filesystem": McpServerDef(
            key="filesystem",
            display_name="Filesystem",
            description="Acceso controlado a archivos del proyecto",
            command="npx",
            args=("-y", "@modelcontextprotocol/server-filesystem", "."),
        ),
        "github": McpServerDef(
            key="github",
            display_name="GitHub",
            description="Issues, PRs y repositorios de GitHub",
            command="npx",
            args=("-y", "@modelcontextprotocol/server-github"),
            env=MappingProxyType(
                {"GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_PERSONAL_ACCESS_TOKEN}"}
            ),
        ),
        "context7": McpServerDef(
            key="context7",
            display_name="Context7",
            description="Documentación actualizada de librerías y frameworks",
            command="npx",
            args=("-y", "@upstash/context7-mcp"),
        ),
        "memory": McpServerDef(
            key="memory",
            display_name="Memory",
            description="Grafo de conocimiento persistente para agentes",
            command="npx",
            args=("-y", "@modelcontextprotocol/server-memory"),
        ),
        "sqlite": McpServerDef(
            key="sqlite",
            display_name="SQLite",
            description="Consultas y esquema sobre base de datos SQLite local",
            command="uvx",
            args=("mcp-server-sqlite", "--db-path", "./data.db"),
        ),
        "postgres": McpServerDef(
            key="postgres",
            display_name="PostgreSQL",
            description="Inspección y consultas sobre PostgreSQL",
            command="npx",
            args=("-y", "@modelcontextprotocol/server-postgres"),
            env=MappingProxyType({"DATABASE_URL": "${DATABASE_URL}"}),
        ),
    }
)


def ides_support_project_mcp(ides: tuple[str, ...]) -> bool:
    """Indica si alguno de los IDEs seleccionados gestiona MCP a nivel de proyecto."""
    return any(ide in MCP_SUPPORTED_IDES for ide in ides)


def parse_mcp_selection(raw: str) -> tuple[str, ...]:
    """Parsea selección de MCPs (`''`, `'none'`, `'1,3'`, `'filesystem,github'`, `'all'`)."""
    cleaned = raw.strip()
    if not cleaned or cleaned.lower() in {"none", "ninguno", "0"}:
        return ()

    if cleaned.lower() in {"all", "todos", "*"}:
        return MCP_ORDER

    tokens = [token.strip().lower() for token in cleaned.split(",") if token.strip()]
    if not tokens:
        return ()

    selected: list[str] = []
    seen: set[str] = set()
    for token in tokens:
        if token.isdigit():
            index = int(token) - 1
            if not (0 <= index < len(MCP_ORDER)):
                raise ValueError(
                    f"Opción MCP '{token}' fuera de rango. Elige entre 1 y {len(MCP_ORDER)} (o Enter para ninguno)."
                )
            key = MCP_ORDER[index]
        elif token in MCP_CATALOG:
            key = token
        else:
            valid = ", ".join(MCP_ORDER)
            raise ValueError(
                f"MCP '{token}' no reconocido. Opciones válidas: {valid} (o 'all' / 'none')."
            )

        if key not in seen:
            seen.add(key)
            selected.append(key)

    return tuple(selected)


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
