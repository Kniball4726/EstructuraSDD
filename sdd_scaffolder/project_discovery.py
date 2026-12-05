"""Inspección de solo lectura de proyectos SDD existentes (IDEs, constitución y `src/`)."""

from __future__ import annotations

from pathlib import Path

from .config import DEFAULT_SRC_DIR

_NON_SOURCE_DIRS = frozenset({"docs", "specs", "tests"})

_IDE_MARKERS: tuple[tuple[str, tuple[Path, ...]], ...] = (
    ("opencode", (Path("opencode.json"), Path(".opencode"))),
    ("antigravity", (Path("GEMINI.md"), Path(".agents") / "rules")),
    ("spec-kit", (Path(".specify"),)),
    ("claude-code", (Path("CLAUDE.md"), Path(".claude"))),
    ("cursor", (Path(".cursor"),)),
    ("vscode-copilot", (Path(".github") / "copilot-instructions.md", Path(".vscode") / "mcp.json")),
    ("codex", (Path(".codex"),)),
    ("grok", (Path("GROK.md"), Path(".grok"))),
)


class InvalidProjectError(FileNotFoundError):
    """Error lanzado cuando la ruta destino no es un proyecto SDD válido."""


def resolve_existing_sdd_project(project_root: Path) -> Path:
    """Valida que la ruta exista y corresponda a un proyecto SDD."""
    resolved = project_root.resolve()
    if not resolved.is_dir():
        raise InvalidProjectError(
            f"La ruta del proyecto '{project_root}' no existe o no es una carpeta."
        )
    if not (resolved / "specs").is_dir() and not (resolved / "AGENTS.md").is_file():
        raise InvalidProjectError(
            f"La carpeta '{resolved}' no parece ser un proyecto SDD (falta 'specs/' y 'AGENTS.md')."
        )
    return resolved


def detect_ides(project_root: Path) -> tuple[str, ...]:
    """Detecta los IDEs/agentes configurados según sus archivos o carpetas nativas."""
    detected: list[str] = []
    for key, markers in _IDE_MARKERS:
        if any((project_root / marker).exists() for marker in markers):
            detected.append(key)
    return tuple(detected)


def find_constitution_path(project_root: Path) -> Path | None:
    """Localiza `constitution.md` en `docs/` o en `.specify/memory/`."""
    for rel in (Path("docs") / "constitution.md", Path(".specify") / "memory" / "constitution.md"):
        if (project_root / rel).is_file():
            return rel
    return None


def detect_src_dir(project_root: Path) -> str:
    """Detecta la carpeta de código fuente existente o usa el valor por defecto."""
    if (project_root / DEFAULT_SRC_DIR).is_dir():
        return DEFAULT_SRC_DIR

    candidates = [
        entry.name
        for entry in project_root.iterdir()
        if entry.is_dir()
        and not entry.name.startswith(".")
        and entry.name.lower() not in _NON_SOURCE_DIRS
    ]
    if len(candidates) == 1:
        return candidates[0]
    return DEFAULT_SRC_DIR
