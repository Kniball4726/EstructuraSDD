"""Configuración y modelos de datos para el generador de scaffolding SDD."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from types import MappingProxyType

from .app_types import DEFAULT_APP_TYPE
from .ide_profiles import DEFAULT_IDES
from .mcp_catalog import DEFAULT_MCPS
from .presets import DEFAULT_PRESET_NAME

DEFAULT_AGENT_DIRS: tuple[str, ...] = (".opencode", ".agents")
DEFAULT_AGENT_SUBDIRS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        ".agents": ("skills",),
        ".opencode": ("commands",),
    }
)
DEFAULT_SRC_DIR: str = "src"
INITIAL_SPEC_ID: str = "001"


@dataclass(frozen=True)
class ScaffoldConfig:
    """Parámetros de entrada para generar un proyecto con estructura SDD."""

    project_name: str
    base_dir: Path = field(default_factory=Path.cwd)
    src_dir: str = DEFAULT_SRC_DIR
    agent_dirs: tuple[str, ...] = DEFAULT_AGENT_DIRS
    ides: tuple[str, ...] = DEFAULT_IDES
    mcps: tuple[str, ...] = DEFAULT_MCPS
    initial_spec_id: str = INITIAL_SPEC_ID
    preset: str = DEFAULT_PRESET_NAME
    app_type: str = DEFAULT_APP_TYPE
    init_git: bool = False
    templates_dir: Path | None = None
    overwrite: bool = False
    created_on: date = field(default_factory=date.today)

    @property
    def project_root(self) -> Path:
        """Ruta absoluta o relativa de la carpeta raíz del proyecto."""
        return self.base_dir / self.project_name


@dataclass(frozen=True)
class ScaffoldPlan:
    """Representación declarativa de carpetas y archivos a crear."""

    directories: tuple[Path, ...]
    files: tuple[tuple[Path, str], ...]


@dataclass(frozen=True)
class ScaffoldResult:
    """Resumen del resultado tras ejecutar la generación en disco."""

    project_root: Path
    created_directories: tuple[Path, ...]
    created_files: tuple[Path, ...]
    git_initialized: bool = False


@dataclass(frozen=True)
class SpecResult:
    """Resumen tras crear una nueva iteración en `specs/<NNN>/`."""

    spec_id: str
    spec_dir: Path
    created_files: tuple[Path, ...]
