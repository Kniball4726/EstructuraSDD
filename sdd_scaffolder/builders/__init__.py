"""Registro central de constructores de scaffolding por IDE."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType

from .agent_clis import (
    build_antigravity,
    build_claude_code,
    build_codex,
    build_grok,
    build_opencode,
)
from .context import BuilderContext, IdeArtifacts
from .editor_suites import build_cursor, build_speckit, build_vscode_copilot

IdeBuilderFn = Callable[[BuilderContext], tuple[list[Path], list[tuple[Path, str]]]]

IDE_BUILDERS: Mapping[str, IdeBuilderFn] = MappingProxyType(
    {
        "opencode": build_opencode,
        "antigravity": build_antigravity,
        "spec-kit": build_speckit,
        "claude-code": build_claude_code,
        "cursor": build_cursor,
        "vscode-copilot": build_vscode_copilot,
        "codex": build_codex,
        "grok": build_grok,
    }
)

__all__ = ["IDE_BUILDERS", "BuilderContext", "IdeArtifacts", "IdeBuilderFn"]
