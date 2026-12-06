"""Persistencia de preferencias de usuario en `~/.sdd-init.toml`."""

from __future__ import annotations

import json
import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .cli_style import CliStyler
from .validators import (
    ValidationError,
    validate_app_type,
    validate_directory_name,
    validate_ides,
    validate_mcps,
    validate_output_dir,
    validate_preset_name,
)

USER_CONFIG_ENV_VAR: str = "SDD_INIT_CONFIG"
DEFAULT_CONFIG_FILENAME: str = ".sdd-init.toml"


@dataclass(frozen=True)
class UserPreferences:
    """Preferencias por defecto guardadas por el usuario en `~/.sdd-init.toml`."""

    ides: tuple[str, ...] | None = None
    mcps: tuple[str, ...] | None = None
    app_type: str | None = None
    preset: str | None = None
    src_dir: str | None = None
    output_dir: Path | None = None

    @property
    def is_empty(self) -> bool:
        return (
            self.ides is None
            and self.mcps is None
            and self.app_type is None
            and self.preset is None
            and self.src_dir is None
            and self.output_dir is None
        )


def default_user_config_path() -> Path:
    """Resuelve la ruta de `~/.sdd-init.toml` respetando la variable `SDD_INIT_CONFIG`."""
    override = os.environ.get(USER_CONFIG_ENV_VAR, "").strip()
    if override:
        return Path(override).expanduser()
    return Path.home() / DEFAULT_CONFIG_FILENAME


def _parse_str_list_or_str(value: object, field_name: str) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return ",".join(value)
    raise ValidationError(
        f"La clave '{field_name}' en la configuración debe ser texto o lista de textos."
    )


def load_user_preferences(config_path: Path | None = None) -> UserPreferences:
    """Carga y valida las preferencias desde `~/.sdd-init.toml` si el archivo existe."""
    target = config_path or default_user_config_path()
    if not target.is_file():
        return UserPreferences()

    try:
        raw_data = tomllib.loads(target.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ValidationError(
            f"No se pudo leer la configuración de usuario '{target}': {exc}"
        ) from exc

    section = raw_data.get("defaults", raw_data)
    if not isinstance(section, dict):
        raise ValidationError(
            f"La sección '[defaults]' en '{target}' debe ser una tabla TOML válida."
        )

    ides = (
        validate_ides(_parse_str_list_or_str(section["ides"], "ides"))
        if "ides" in section
        else None
    )
    mcps = (
        validate_mcps(_parse_str_list_or_str(section["mcps"], "mcps"))
        if "mcps" in section
        else None
    )
    app_type = (
        validate_app_type(str(section["app_type"])) if "app_type" in section else None
    )
    preset = validate_preset_name(str(section["preset"])) if "preset" in section else None
    src_dir = (
        validate_directory_name(str(section["src_dir"]), field_label="carpeta de código")
        if "src_dir" in section
        else None
    )
    output_dir: Path | None = None
    if "output_dir" in section:
        raw_output = section["output_dir"]
        if not isinstance(raw_output, str):
            raise ValidationError(
                "La clave 'output_dir' en la configuración debe ser una ruta de texto."
            )
        output_dir = validate_output_dir(raw_output)

    return UserPreferences(
        ides=ides,
        mcps=mcps,
        app_type=app_type,
        preset=preset,
        src_dir=src_dir,
        output_dir=output_dir,
    )


def save_user_preferences(
    prefs: UserPreferences,
    config_path: Path | None = None,
) -> Path:
    """Guarda las preferencias validadas en `~/.sdd-init.toml` en formato TOML limpio."""
    target = config_path or default_user_config_path()
    lines = ["# Preferencias por defecto de sdd-init", "[defaults]"]

    if prefs.ides is not None:
        validated_ides = validate_ides(prefs.ides)
        items = ", ".join(json.dumps(item) for item in validated_ides)
        lines.append(f"ides = [{items}]")
    if prefs.mcps is not None:
        validated_mcps = validate_mcps(prefs.mcps)
        items = ", ".join(json.dumps(item) for item in validated_mcps)
        lines.append(f"mcps = [{items}]")
    if prefs.app_type is not None:
        lines.append(f"app_type = {json.dumps(validate_app_type(prefs.app_type))}")
    if prefs.preset is not None:
        lines.append(f"preset = {json.dumps(validate_preset_name(prefs.preset))}")
    if prefs.src_dir is not None:
        validated_src = validate_directory_name(prefs.src_dir, field_label="carpeta de código")
        lines.append(f"src_dir = {json.dumps(validated_src)}")
    if prefs.output_dir is not None:
        validated_output = validate_output_dir(prefs.output_dir)
        lines.append(f"output_dir = {json.dumps(str(validated_output))}")

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def reset_user_preferences(config_path: Path | None = None) -> bool:
    """Elimina el archivo `~/.sdd-init.toml` si existe y devuelve si se borró."""
    target = config_path or default_user_config_path()
    if target.is_file():
        target.unlink()
        return True
    return False


def format_user_preferences(
    prefs: UserPreferences,
    config_path: Path,
    styler: CliStyler | None = None,
) -> str:
    """Formatea un resumen legible de las preferencias actuales del usuario."""
    style = styler or CliStyler(enabled=False)
    lines = [f"{style.bold('Archivo de preferencias:')} {config_path}"]
    if prefs.is_empty:
        lines.append(
            style.dim(
                "Sin preferencias guardadas. Usa 'sdd-init config --ide ... --preset ...' para definirlas."
            )
        )
        return "\n".join(lines)

    if prefs.ides is not None:
        lines.append(f"  - ides: {', '.join(prefs.ides)}")
    if prefs.mcps is not None:
        lines.append(f"  - mcps: {', '.join(prefs.mcps) if prefs.mcps else 'none'}")
    if prefs.app_type is not None:
        lines.append(f"  - app_type: {prefs.app_type}")
    if prefs.preset is not None:
        lines.append(f"  - preset: {prefs.preset}")
    if prefs.src_dir is not None:
        lines.append(f"  - src_dir: {prefs.src_dir}")
    if prefs.output_dir is not None:
        lines.append(f"  - output_dir: {prefs.output_dir}")
    return "\n".join(lines)
