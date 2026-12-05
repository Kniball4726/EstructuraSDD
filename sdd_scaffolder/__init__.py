"""Generador automatizado de scaffolding para Spec-Driven Development (SDD)."""

from .blueprint import build_scaffold_plan
from .config import (
    DEFAULT_AGENT_DIRS,
    DEFAULT_AGENT_SUBDIRS,
    DEFAULT_SRC_DIR,
    INITIAL_SPEC_ID,
    ScaffoldConfig,
    ScaffoldPlan,
    ScaffoldResult,
    SpecResult,
)
from .generator import ProjectExistsError, create_sdd_project
from .git_ops import GitInitError, init_git_repository
from .ide_profiles import (
    DEFAULT_IDE,
    DEFAULT_IDES,
    IDE_ORDER,
    IDE_PROFILES,
    IdeProfile,
    parse_ide_selection,
)
from .presets import DEFAULT_PRESET_NAME, PRESETS, ProjectPreset, get_preset
from .specs import InvalidProjectError, add_spec_iteration, find_next_spec_id
from .validators import ValidationError

__all__ = [
    "DEFAULT_AGENT_DIRS",
    "DEFAULT_AGENT_SUBDIRS",
    "DEFAULT_IDE",
    "DEFAULT_IDES",
    "DEFAULT_PRESET_NAME",
    "DEFAULT_SRC_DIR",
    "IDE_ORDER",
    "IDE_PROFILES",
    "INITIAL_SPEC_ID",
    "PRESETS",
    "GitInitError",
    "IdeProfile",
    "InvalidProjectError",
    "ProjectExistsError",
    "ProjectPreset",
    "ScaffoldConfig",
    "ScaffoldPlan",
    "ScaffoldResult",
    "SpecResult",
    "ValidationError",
    "add_spec_iteration",
    "build_scaffold_plan",
    "create_sdd_project",
    "find_next_spec_id",
    "get_preset",
    "init_git_repository",
    "parse_ide_selection",
]
