"""Construcción declarativa del plano de carpetas y archivos SDD."""

from __future__ import annotations

from pathlib import Path

from .config import (
    DEFAULT_AGENT_DIRS,
    DEFAULT_AGENT_SUBDIRS,
    ScaffoldConfig,
    ScaffoldPlan,
)
from .ide_builders import build_ide_artifacts
from .ide_profiles import (
    DEFAULT_IDES,
    includes_docs_constitution,
    primary_constitution_path,
)
from .stack_builders import build_stack_artifacts
from .templates import (
    render_agents_md,
    render_constitution_md,
    render_gitignore,
    render_memory_md,
    render_opencode_commands,
    render_opencode_json,
    render_plan_md,
    render_spec_md,
    render_tasks_md,
)
from .validators import normalize_config

_PlanEntries = tuple[list[Path], list[tuple[Path, str]]]


def _build_custom_agent_directories(agent_dirs: tuple[str, ...]) -> tuple[Path, ...]:
    """Expande carpetas personalizadas de agentes junto con sus subcarpetas estándar."""
    directories: list[Path] = []
    for agent_dir in agent_dirs:
        base_path = Path(agent_dir)
        directories.append(base_path)
        for subdir in DEFAULT_AGENT_SUBDIRS.get(agent_dir.lower(), ()):
            directories.append(base_path / subdir)
    return tuple(directories)


def _find_empty_leaf_directories(
    directories: tuple[Path, ...],
    files: list[tuple[Path, str]],
) -> tuple[Path, ...]:
    """Identifica directorios hoja sin subdirectorios ni archivos para añadir `.gitkeep`."""
    non_empty: set[Path] = set()
    for directory in directories:
        for parent in directory.parents:
            if parent != Path("."):
                non_empty.add(parent)
    for file_path, _ in files:
        for parent in file_path.parents:
            if parent != Path("."):
                non_empty.add(parent)

    return tuple(directory for directory in directories if directory not in non_empty)


def _is_custom_agent_dirs_override(config: ScaffoldConfig) -> bool:
    """Detecta uso explícito legado de `agent_dirs` personalizado con IDE por defecto."""
    return config.ides == DEFAULT_IDES and config.agent_dirs != DEFAULT_AGENT_DIRS


def _collect_ide_layer(normalized: ScaffoldConfig) -> tuple[list[Path], list[tuple[Path, str]], str | None]:
    """Recopila carpetas, archivos y líneas resumen para los IDEs (o `agent_dirs` legado)."""
    if _is_custom_agent_dirs_override(normalized):
        directories = list(_build_custom_agent_directories(normalized.agent_dirs))
        files: list[tuple[Path, str]] = []
        opencode_dir = next(
            (Path(d) for d in normalized.agent_dirs if d.lower() == ".opencode"),
            None,
        )
        if opencode_dir is not None:
            files.append((Path("opencode.json"), render_opencode_json(normalized.mcps)))
            commands_dir = opencode_dir / "commands"
            for filename, content in render_opencode_commands(
                normalized.src_dir, templates_dir=normalized.templates_dir
            ):
                files.append((commands_dir / filename, content))
        return directories, files, None

    ide_artifacts = build_ide_artifacts(
        ides=normalized.ides,
        project_name=normalized.project_name,
        src_dir=normalized.src_dir,
        preset_name=normalized.preset,
        created_on=normalized.created_on,
        mcps=normalized.mcps,
        app_type_name=normalized.app_type,
        templates_dir=normalized.templates_dir,
    )
    return (
        list(ide_artifacts.directories),
        list(ide_artifacts.files),
        "\n".join(ide_artifacts.summary_lines),
    )


def _collect_constitution_layer(normalized: ScaffoldConfig) -> _PlanEntries:
    """Agrega `docs/constitution.md` cuando la combinación de IDEs lo requiere."""
    if not includes_docs_constitution(normalized.ides):
        return [], []
    content = render_constitution_md(
        normalized.project_name,
        normalized.src_dir,
        preset_name=normalized.preset,
        app_type_name=normalized.app_type,
        templates_dir=normalized.templates_dir,
    )
    return [Path("docs")], [(Path("docs") / "constitution.md", content)]


def _collect_core_sdd_layer(
    normalized: ScaffoldConfig,
    *,
    constitution_path: str,
    agents_section: str | None,
) -> _PlanEntries:
    """Construye directorios y documentos SDD base (`AGENTS.md`, `MEMORY.md`, `specs/001/`)."""
    spec_dir = Path("specs") / normalized.initial_spec_id
    templates_dir = normalized.templates_dir
    directories = [Path("specs"), spec_dir, Path("tests"), Path(normalized.src_dir)]
    files = [
        (
            Path("AGENTS.md"),
            render_agents_md(
                normalized.project_name,
                normalized.src_dir,
                normalized.agent_dirs,
                constitution_path=constitution_path,
                agents_section=agents_section,
                templates_dir=templates_dir,
            ),
        ),
        (
            Path("MEMORY.md"),
            render_memory_md(
                normalized.project_name,
                normalized.created_on,
                preset_name=normalized.preset,
                templates_dir=templates_dir,
            ),
        ),
        (
            Path(".gitignore"),
            render_gitignore(preset_name=normalized.preset, templates_dir=templates_dir),
        ),
        (
            spec_dir / "spec.md",
            render_spec_md(
                normalized.project_name,
                normalized.initial_spec_id,
                normalized.created_on,
                app_type_name=normalized.app_type,
                templates_dir=templates_dir,
            ),
        ),
        (
            spec_dir / "plan.md",
            render_plan_md(
                normalized.project_name,
                normalized.initial_spec_id,
                normalized.src_dir,
                preset_name=normalized.preset,
                app_type_name=normalized.app_type,
                templates_dir=templates_dir,
            ),
        ),
        (
            spec_dir / "tasks.md",
            render_tasks_md(
                normalized.project_name,
                normalized.initial_spec_id,
                app_type_name=normalized.app_type,
                templates_dir=templates_dir,
            ),
        ),
    ]
    return directories, files


def build_scaffold_plan(config: ScaffoldConfig) -> ScaffoldPlan:
    """Construye la lista ordenada de carpetas y archivos relativos al proyecto."""
    normalized = normalize_config(config)
    constitution_path = primary_constitution_path(normalized.ides)

    directories_list, files, agents_section = _collect_ide_layer(normalized)
    const_dirs, const_files = _collect_constitution_layer(normalized)
    core_dirs, core_files = _collect_core_sdd_layer(
        normalized,
        constitution_path=constitution_path,
        agents_section=agents_section,
    )
    stack_artifacts = build_stack_artifacts(
        preset_name=normalized.preset,
        project_name=normalized.project_name,
        src_dir=normalized.src_dir,
        templates_dir=normalized.templates_dir,
    )

    directories_list.extend(const_dirs)
    directories_list.extend(core_dirs)
    directories_list.extend(stack_artifacts.directories)

    files.extend(const_files)
    files.extend(core_files)
    files.extend(stack_artifacts.files)

    deduped_dirs = tuple(dict.fromkeys(directories_list))
    for empty_dir in _find_empty_leaf_directories(deduped_dirs, files):
        files.append((empty_dir / ".gitkeep", ""))

    return ScaffoldPlan(directories=deduped_dirs, files=tuple(files))
