"""Catálogo de servidores MCP y parseo de selección del usuario."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from .suggestions import format_suggestion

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
            suggestion = format_suggestion(token, MCP_ORDER)
            raise ValueError(
                f"MCP '{token}' no reconocido.{suggestion} Opciones válidas: {valid} (o 'all' / 'none')."
            )

        if key not in seen:
            seen.add(key)
            selected.append(key)

    return tuple(selected)
