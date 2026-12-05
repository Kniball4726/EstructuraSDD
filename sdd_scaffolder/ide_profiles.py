"""Registro de perfiles de IDE/agente y utilidades puras de selección."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from .suggestions import format_suggestion


@dataclass(frozen=True)
class IdeProfile:
    """Metadatos de un IDE o entorno agéntico soportado."""

    key: str
    display_name: str
    summary_bullet: str
    reserved_dirs: tuple[str, ...] = ()


DEFAULT_IDE: str = "opencode"
DEFAULT_IDES: tuple[str, ...] = (DEFAULT_IDE,)

IDE_ORDER: tuple[str, ...] = (
    "opencode",
    "antigravity",
    "spec-kit",
    "claude-code",
    "cursor",
    "vscode-copilot",
    "codex",
    "grok",
)

IDE_PROFILES: Mapping[str, IdeProfile] = MappingProxyType(
    {
        "opencode": IdeProfile(
            key="opencode",
            display_name="OpenCode",
            summary_bullet=(
                "- `.opencode/` y `.agents/`: configuración de OpenCode "
                "(`.opencode/commands/` y `.agents/skills/`) y `opencode.json` para MCP."
            ),
            reserved_dirs=(".opencode", ".agents"),
        ),
        "antigravity": IdeProfile(
            key="antigravity",
            display_name="Antigravity",
            summary_bullet=(
                "- `GEMINI.md`, `.agents/rules/` y `.agents/skills/`: reglas y skills "
                "nativas del workspace para Antigravity."
            ),
            reserved_dirs=(".agents",),
        ),
        "spec-kit": IdeProfile(
            key="spec-kit",
            display_name="GitHub Spec Kit",
            summary_bullet=(
                "- `.specify/` y `.github/prompts/`: constitución, plantillas, scripts "
                "y prompts `/speckit.*` de GitHub Spec Kit."
            ),
            reserved_dirs=(".specify", ".github"),
        ),
        "claude-code": IdeProfile(
            key="claude-code",
            display_name="Claude Code",
            summary_bullet=(
                "- `CLAUDE.md`, `.claude/` y `.mcp.json`: instrucciones, comandos, "
                "skills y servidores MCP para Claude Code."
            ),
            reserved_dirs=(".claude",),
        ),
        "cursor": IdeProfile(
            key="cursor",
            display_name="Cursor",
            summary_bullet=(
                "- `.cursor/rules/sdd.mdc` y `.cursor/mcp.json`: reglas siempre activas "
                "y configuración MCP para Cursor."
            ),
            reserved_dirs=(".cursor",),
        ),
        "vscode-copilot": IdeProfile(
            key="vscode-copilot",
            display_name="VS Code + GitHub Copilot",
            summary_bullet=(
                "- `.github/copilot-instructions.md`, `.github/prompts/` y `.vscode/mcp.json`: "
                "instrucciones, prompts SDD y MCP para VS Code + Copilot."
            ),
            reserved_dirs=(".github", ".vscode"),
        ),
        "codex": IdeProfile(
            key="codex",
            display_name="ChatGPT / Codex",
            summary_bullet=(
                "- `.codex/config.toml` y `.agents/skills/`: configuración y Agent Skills "
                "nativas para OpenAI Codex / ChatGPT."
            ),
            reserved_dirs=(".codex", ".agents"),
        ),
        "grok": IdeProfile(
            key="grok",
            display_name="Grok",
            summary_bullet=(
                "- `GROK.md` y `.grok/`: reglas, skills y `config.toml` con MCP para Grok."
            ),
            reserved_dirs=(".grok",),
        ),
    }
)


def parse_ide_selection(raw: str) -> tuple[str, ...]:
    """Convierte texto del usuario (`'1,2'`, `'antigravity,codex'`, `'all'`, `''`) en claves válidas."""
    cleaned = raw.strip()
    if not cleaned:
        return DEFAULT_IDES

    if cleaned.lower() in {"all", "todos", "*"}:
        return IDE_ORDER

    tokens = [token.strip().lower() for token in cleaned.split(",") if token.strip()]
    if not tokens:
        return DEFAULT_IDES

    selected: list[str] = []
    seen: set[str] = set()
    for token in tokens:
        if token.isdigit():
            index = int(token) - 1
            if not (0 <= index < len(IDE_ORDER)):
                raise ValueError(
                    f"Opción '{token}' fuera de rango. Elige números entre 1 y {len(IDE_ORDER)}."
                )
            key = IDE_ORDER[index]
        elif token in IDE_PROFILES:
            key = token
        else:
            valid = ", ".join(IDE_ORDER)
            suggestion = format_suggestion(token, IDE_ORDER)
            raise ValueError(
                f"IDE '{token}' no reconocido.{suggestion} Opciones válidas: {valid} (o 'all')."
            )

        if key not in seen:
            seen.add(key)
            selected.append(key)

    return tuple(selected)


def primary_constitution_path(ides: tuple[str, ...]) -> str:
    """Devuelve la ruta principal de `constitution.md` según los IDEs elegidos."""
    if ides == ("spec-kit",):
        return ".specify/memory/constitution.md"
    return "docs/constitution.md"


def includes_docs_constitution(ides: tuple[str, ...]) -> bool:
    """Indica si debe generarse `docs/constitution.md`."""
    return ides != ("spec-kit",)


def reserved_dirs_for_ides(ides: tuple[str, ...]) -> set[str]:
    """Devuelve las carpetas raíz reservadas por los IDEs seleccionados."""
    reserved: set[str] = set()
    for key in ides:
        reserved.update(IDE_PROFILES[key].reserved_dirs)
    return reserved
