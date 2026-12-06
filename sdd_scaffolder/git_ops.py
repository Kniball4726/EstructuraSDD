"""Operaciones de integración con Git para proyectos SDD generados."""

from __future__ import annotations

import subprocess
from pathlib import Path


class GitInitError(RuntimeError):
    """Error lanzado cuando falla la inicialización del repositorio Git."""


def init_git_repository(project_root: Path) -> None:
    """Ejecuta `git init` dentro de `project_root`."""
    try:
        subprocess.run(
            ["git", "init"],
            cwd=project_root,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError as exc:
        raise GitInitError(
            "No se encontró el comando 'git' en el PATH del sistema."
        ) from exc
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or "").strip()
        raise GitInitError(
            f"Error al ejecutar 'git init': {detail or f'código {exc.returncode}'}"
        ) from exc
