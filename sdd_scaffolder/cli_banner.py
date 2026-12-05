"""Banner de bienvenida compacto (Opción D) con soporte ANSI, UTF-8 y fallback ASCII."""

from __future__ import annotations

import shutil
from typing import TextIO

from .cli_style import CliStyler

_MIN_FULL_WIDTH = 52
_INNER_WIDTH = 46

_UNICODE_SAMPLE = "╭╮╰╯─│█▀•"

_LOGO_UNICODE: tuple[str, str, str] = (
    "█▀▀ █▀▄ █▀▄",
    "▀▀█ █ █ █ █",
    "▀▀▀ ▀▀  ▀▀ ",
)

_LOGO_ASCII: tuple[str, str, str] = (
    " __  _   _ ",
    "(__ | \\ | \\",
    "___)|_/ |_/",
)


def _supports_unicode_box(encoding: str | None) -> bool:
    """Comprueba si la codificación de salida puede representar los caracteres del banner."""
    if not encoding:
        return False
    try:
        _UNICODE_SAMPLE.encode(encoding)
    except (LookupError, UnicodeEncodeError):
        return False
    return True


def _resolve_terminal_width(width: int | None) -> int:
    """Devuelve el ancho disponible de terminal o un valor seguro por defecto."""
    if width is not None:
        return width
    return shutil.get_terminal_size(fallback=(80, 24)).columns


def _pad_visible(styled_text: str, visible_len: int, target_width: int) -> str:
    """Rellena con espacios a la derecha según la longitud visible (sin contar códigos ANSI)."""
    padding = max(0, target_width - visible_len)
    return styled_text + (" " * padding)


def render_welcome_banner(
    version: str,
    *,
    styler: CliStyler | None = None,
    encoding: str | None = "utf-8",
    width: int | None = None,
) -> str:
    """Renderiza el banner de bienvenida (Opción D) con degradación elegante a ASCII/angosto."""
    style = styler or CliStyler(enabled=False)
    use_unicode = _supports_unicode_box(encoding)
    cols = _resolve_terminal_width(width)

    if cols < _MIN_FULL_WIDTH:
        bullet = "•" if use_unicode else "-"
        title = f"{style.bold('sdd-init')} {style.dim(f'v{version}')}"
        subtitle = style.dim(f"Spec-Driven Development CLI {bullet} Multi-IDE")
        return f"{title}\n{subtitle}"

    if use_unicode:
        tl, tr, bl, br, h, v, bullet = "╭", "╮", "╰", "╯", "─", "│", "•"
        logo_lines = _LOGO_UNICODE
    else:
        tl, tr, bl, br, h, v, bullet = "+", "+", "+", "+", "-", "|", "*"
        logo_lines = _LOGO_ASCII

    right_plain = (
        f"sdd-init  v{version}",
        "Spec-Driven Development CLI",
        f"Multi-IDE {bullet} MCP {bullet} Specs",
    )
    right_styled = (
        f"{style.bold('sdd-init')}  {style.dim(f'v{version}')}",
        "Spec-Driven Development CLI",
        style.dim(f"Multi-IDE {bullet} MCP {bullet} Specs"),
    )

    content_width = max(
        _INNER_WIDTH,
        *(2 + len(logo) + 3 + len(text) + 2 for logo, text in zip(logo_lines, right_plain, strict=True)),
    )

    top_border = style.dim(f"{tl}{h * content_width}{tr}")
    bottom_border = style.dim(f"{bl}{h * content_width}{br}")
    border_v = style.dim(v)

    body_lines: list[str] = []
    for logo, plain_text, styled_text in zip(logo_lines, right_plain, right_styled, strict=True):
        visible_len = 2 + len(logo) + 3 + len(plain_text)
        styled_row = f"  {style.info(style.bold(logo))}   {styled_text}"
        padded = _pad_visible(styled_row, visible_len, content_width)
        body_lines.append(f"{border_v}{padded}{border_v}")

    return "\n".join([top_border, *body_lines, bottom_border])


def print_welcome_banner(
    out_stream: TextIO,
    styler: CliStyler,
    *,
    version: str,
    no_banner: bool = False,
) -> None:
    """Imprime el banner de bienvenida en `out_stream` salvo que `no_banner=True`."""
    if no_banner:
        return
    banner = render_welcome_banner(
        version,
        styler=styler,
        encoding=getattr(out_stream, "encoding", "utf-8"),
    )
    print(f"\n{banner}\n", file=out_stream)
