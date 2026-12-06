"""Generador automatizado de scaffolding para Spec-Driven Development (SDD)."""

from ._version import __version__
from .app_types import (
    APP_TYPE_ORDER,
    APP_TYPES,
    DEFAULT_APP_TYPE,
    AppTypeProfile,
    get_app_type,
    parse_app_type_selection,
)
from .blueprint import build_scaffold_plan
from .cli_completion import SUPPORTED_SHELLS, render_shell_completion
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
    McpRemovalResult,
    McpSyncResult,
    add_ides_to_project,
    add_mcps_to_project,
    remove_mcps_from_project,
    sync_mcps_across_ides,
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
from .presets import DEFAULT_PRESET_NAME, PRESET_ORDER, PRESETS, ProjectPreset, get_preset
from .specs import InvalidProjectError, add_spec_iteration, find_next_spec_id
from .stack_builders import StackArtifacts, build_stack_artifacts
from .user_prefs import (
    UserPreferences,
    load_user_preferences,
    reset_user_preferences,
    save_user_preferences,
)
from .validators import ValidationError

__all__ = [
    "__version__",
    "APP_TYPES",
    "APP_TYPE_ORDER",
    "DEFAULT_AGENT_DIRS",
    "DEFAULT_AGENT_SUBDIRS",
    "DEFAULT_APP_TYPE",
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
    "PRESET_ORDER",
    "SUPPORTED_SHELLS",
    "AppTypeProfile",
    "GitInitError",
    "IdeAdditionResult",
    "IdeProfile",
    "InvalidProjectError",
    "McpAdditionResult",
    "McpRemovalResult",
    "McpServerDef",
    "McpSyncResult",
    "ProjectAudit",
    "ProjectExistsError",
    "ProjectPreset",
    "ScaffoldConfig",
    "ScaffoldPlan",
    "ScaffoldResult",
    "SpecAudit",
    "SpecResult",
    "StackArtifacts",
    "UserPreferences",
    "ValidationError",
    "add_ides_to_project",
    "add_mcps_to_project",
    "add_spec_iteration",
    "audit_sdd_project",
    "audit_to_dict",
    "build_scaffold_plan",
    "build_stack_artifacts",
    "create_sdd_project",
    "find_next_spec_id",
    "format_audit_json",
    "format_audit_report",
    "get_app_type",
    "get_preset",
    "ides_support_project_mcp",
    "init_git_repository",
    "load_user_preferences",
    "parse_app_type_selection",
    "parse_ide_selection",
    "parse_mcp_selection",
    "remove_mcps_from_project",
    "render_shell_completion",
    "reset_user_preferences",
    "save_user_preferences",
    "sync_mcps_across_ides",
]
