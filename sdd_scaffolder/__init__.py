"""Generador automatizado de scaffolding para Spec-Driven Development (SDD)."""

from ._version import __version__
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
from .doctor import (
    ProjectAudit,
    SpecAudit,
    audit_sdd_project,
    audit_to_dict,
    format_audit_json,
    format_audit_report,
)
from .extensions import (
    IdeAdditionResult,
    McpAdditionResult,
    add_ides_to_project,
    add_mcps_to_project,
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
from .mcp_catalog import (
    DEFAULT_MCPS,
    MCP_CATALOG,
    MCP_ORDER,
    McpServerDef,
    ides_support_project_mcp,
    parse_mcp_selection,
)
from .presets import DEFAULT_PRESET_NAME, PRESETS, ProjectPreset, get_preset
from .specs import InvalidProjectError, add_spec_iteration, find_next_spec_id
from .validators import ValidationError

__all__ = [
    "__version__",
    "DEFAULT_AGENT_DIRS",
    "DEFAULT_AGENT_SUBDIRS",
    "DEFAULT_IDE",
    "DEFAULT_IDES",
    "DEFAULT_MCPS",
    "DEFAULT_PRESET_NAME",
    "DEFAULT_SRC_DIR",
    "IDE_ORDER",
    "IDE_PROFILES",
    "INITIAL_SPEC_ID",
    "MCP_CATALOG",
    "MCP_ORDER",
    "PRESETS",
    "GitInitError",
    "IdeAdditionResult",
    "IdeProfile",
    "InvalidProjectError",
    "McpAdditionResult",
    "McpServerDef",
    "ProjectAudit",
    "ProjectExistsError",
    "ProjectPreset",
    "ScaffoldConfig",
    "ScaffoldPlan",
    "ScaffoldResult",
    "SpecAudit",
    "SpecResult",
    "ValidationError",
    "add_ides_to_project",
    "add_mcps_to_project",
    "add_spec_iteration",
    "audit_sdd_project",
    "audit_to_dict",
    "build_scaffold_plan",
    "create_sdd_project",
    "find_next_spec_id",
    "format_audit_json",
    "format_audit_report",
    "get_preset",
    "ides_support_project_mcp",
    "init_git_repository",
    "parse_ide_selection",
    "parse_mcp_selection",
]
