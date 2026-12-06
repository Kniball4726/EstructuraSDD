"""Helpers reutilizables de argumentos `argparse` compartidos por los parsers del CLI."""

from __future__ import annotations

import argparse
from pathlib import Path

from .ide_profiles import IDE_ORDER
from .presets import DEFAULT_PRESET_NAME


def add_project_path_argument(parser: argparse.ArgumentParser, help_text: str) -> None:
    """Registra el argumento posicional opcional `project_path`."""
    parser.add_argument(
        "project_path",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help=help_text,
    )


def add_no_color_argument(parser: argparse.ArgumentParser) -> None:
    """Registra el flag global `--no-color`."""
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Desactiva colores ANSI en la salida de consola.",
    )


def add_no_banner_argument(parser: argparse.ArgumentParser) -> None:
    """Registra el flag `--no-banner` para ocultar el encabezado de bienvenida."""
    parser.add_argument(
        "--no-banner",
        action="store_true",
        help="Oculta el banner de bienvenida en los menús interactivos.",
    )


def add_dry_run_argument(parser: argparse.ArgumentParser, help_text: str) -> None:
    """Registra el flag `--dry-run` con su descripción contextual."""
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help=help_text,
    )


def add_ide_filter_argument(parser: argparse.ArgumentParser, help_prefix: str) -> None:
    """Registra el flag `--ide` con la lista actualizada de IDEs soportados."""
    ide_choices_help = ", ".join(IDE_ORDER)
    parser.add_argument(
        "--ide",
        default=None,
        help=f"{help_prefix} Opciones: {ide_choices_help}.",
    )


def add_preset_and_templates_arguments(
    parser: argparse.ArgumentParser,
    preset_help: str,
    *,
    default_preset: str | None = DEFAULT_PRESET_NAME,
) -> None:
    """Registra los flags reutilizados `--preset` y `--templates-dir`."""
    parser.add_argument("--preset", default=default_preset, help=preset_help)
    parser.add_argument(
        "--templates-dir",
        type=Path,
        default=None,
        help="Carpeta opcional con archivos .tmpl propios para sobrescribir plantillas base.",
    )
