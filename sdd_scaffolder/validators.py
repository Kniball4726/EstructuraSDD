"""Validadores puros para nombres de proyecto, perfiles, IDEs y configuración."""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

from .app_types import get_app_type
from .ide_profiles import parse_ide_selection, reserved_dirs_for_ides
from .mcp_catalog import parse_mcp_selection
from .presets import get_preset

if TYPE_CHECKING:
    from .config import ScaffoldConfig

_INVALID_CHARS_PATTERN = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_RESERVED_SDD_DIRS = frozenset({"docs", "specs", "tests"})
_WINDOWS_RESERVED_NAMES = frozenset(
    {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    }
)


class ValidationError(ValueError):
    """Error lanzado cuando un parámetro de scaffolding no es válido."""


def validate_directory_name(name: str, field_label: str = "nombre") -> str:
    """Valida que un nombre de carpeta sea seguro para Windows y POSIX."""
    cleaned = name.strip()
    if not cleaned:
        raise ValidationError(f"El {field_label} no puede estar vacío.")

    if cleaned in {".", ".."}:
        raise ValidationError(
            f"El {field_label} '{cleaned}' no es un nombre de carpeta válido."
        )

    if _INVALID_CHARS_PATTERN.search(cleaned):
        raise ValidationError(
            f"El {field_label} '{cleaned}' contiene caracteres no permitidos "
            '(no uses <>:"/\\|?*).'
        )

    if cleaned.endswith((" ", ".")):
        raise ValidationError(
            f"El {field_label} '{cleaned}' no puede terminar en punto o espacio."
        )

    base_upper = cleaned.split(".", 1)[0].upper()
    if base_upper in _WINDOWS_RESERVED_NAMES:
        raise ValidationError(
            f"El {field_label} '{cleaned}' es un nombre reservado del sistema."
        )

    return cleaned


def validate_project_name(name: str) -> str:
    """Valida el nombre del proyecto raíz."""
    return validate_directory_name(name, field_label="nombre del proyecto")


def validate_agent_dir_name(name: str) -> str:
    """Valida el nombre de una carpeta de configuración de agentes."""
    cleaned = name.strip()
    if not cleaned:
        raise ValidationError("El nombre de carpeta de agente no puede estar vacío.")

    candidate = cleaned[1:] if cleaned.startswith(".") else cleaned
    validate_directory_name(candidate, field_label="nombre de carpeta de agente")
    return cleaned


def validate_preset_name(name: str) -> str:
    """Valida que el perfil exista y devuelve su identificador normalizado."""
    try:
        return get_preset(name).name
    except ValueError as exc:
        raise ValidationError(str(exc)) from exc


def validate_app_type(name: str) -> str:
    """Valida que el tipo de desarrollo exista y devuelve su clave normalizada."""
    try:
        return get_app_type(name).key
    except ValueError as exc:
        raise ValidationError(str(exc)) from exc


def validate_ides(ides: tuple[str, ...] | str) -> tuple[str, ...]:
    """Valida y normaliza uno o varios IDEs seleccionados."""
    raw = ",".join(ides) if isinstance(ides, tuple) else ides
    try:
        return parse_ide_selection(raw)
    except ValueError as exc:
        raise ValidationError(str(exc)) from exc


def validate_mcps(mcps: tuple[str, ...] | str) -> tuple[str, ...]:
    """Valida y normaliza los servidores MCP seleccionados."""
    raw = ",".join(mcps) if isinstance(mcps, tuple) else mcps
    try:
        return parse_mcp_selection(raw)
    except ValueError as exc:
        raise ValidationError(str(exc)) from exc


def validate_templates_dir(templates_dir: Path | None) -> Path | None:
    """Valida que el directorio personalizado de plantillas exista si se especificó."""
    if templates_dir is None:
        return None
    if not templates_dir.is_dir():
        raise ValidationError(
            f"El directorio de plantillas '{templates_dir}' no existe o no es una carpeta."
        )
    return templates_dir


def validate_output_dir(raw_path: str | Path) -> Path:
    """Normaliza y valida la carpeta destino del proyecto (admite `~` y rutas entrecomilladas)."""
    cleaned = str(raw_path).strip()
    if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in {'"', "'"}:
        cleaned = cleaned[1:-1].strip()

    if not cleaned:
        raise ValidationError("La carpeta destino no puede estar vacía.")

    if "\x00" in cleaned:
        raise ValidationError("La carpeta destino contiene caracteres no permitidos.")

    candidate = Path(cleaned).expanduser()
    try:
        exists = candidate.exists()
        is_dir = candidate.is_dir() if exists else False
    except OSError as exc:
        raise ValidationError(f"La ruta destino '{cleaned}' no es válida: {exc}") from exc

    if exists and not is_dir:
        raise ValidationError(
            f"La ruta destino '{candidate}' apunta a un archivo existente, no a una carpeta."
        )
    return candidate


def normalize_config(config: ScaffoldConfig) -> ScaffoldConfig:
    """Valida y normaliza todos los campos de `ScaffoldConfig` en un único punto."""
    from .config import ScaffoldConfig as _ScaffoldConfig

    project_name = validate_project_name(config.project_name)
    src_dir = validate_directory_name(config.src_dir, field_label="carpeta de código")
    spec_id = validate_directory_name(
        config.initial_spec_id, field_label="identificador de spec"
    )
    preset = validate_preset_name(config.preset)
    app_type = validate_app_type(config.app_type)
    ides = validate_ides(config.ides)
    mcps = validate_mcps(config.mcps)
    templates_dir = validate_templates_dir(config.templates_dir)

    seen_agents: set[str] = set()
    normalized_agents: list[str] = []
    for raw_agent in config.agent_dirs:
        agent_dir = validate_agent_dir_name(raw_agent)
        key = agent_dir.lower()
        if key not in seen_agents:
            seen_agents.add(key)
            normalized_agents.append(agent_dir)

    reserved_targets = (
        _RESERVED_SDD_DIRS
        | seen_agents
        | {d.lower() for d in reserved_dirs_for_ides(ides)}
    )
    if src_dir.lower() in reserved_targets:
        raise ValidationError(
            f"La carpeta de código '{src_dir}' entra en conflicto con una carpeta reservada de SDD."
        )

    return _ScaffoldConfig(
        project_name=project_name,
        base_dir=config.base_dir,
        src_dir=src_dir,
        agent_dirs=tuple(normalized_agents),
        ides=ides,
        mcps=mcps,
        initial_spec_id=spec_id,
        preset=preset,
        app_type=app_type,
        init_git=config.init_git,
        templates_dir=templates_dir,
        overwrite=config.overwrite,
        created_on=config.created_on,
    )
