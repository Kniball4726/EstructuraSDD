"""Utilidad ligera de estilo ANSI sin dependencias externas (respeta TTY y `NO_COLOR`)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import TextIO

_RESET = "\033[0m"
_BOLD = "\033[1m"
_DIM = "\033[2m"
_RED = "\033[31m"
_GREEN = "\033[32m"
_YELLOW = "\033[33m"
_CYAN = "\033[36m"


def _enable_windows_ansi() -> None:
    """Habilita procesamiento de secuencias VT100 en consola Windows cuando es posible."""
    if os.name != "nt":
        return
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        return


def resolve_color_enabled(stream: TextIO, *, no_color: bool = False) -> bool:
    """Determina si el stream admite y permite color ANSI según TTY y `NO_COLOR`."""
    if no_color:
        return False
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("TERM", "").lower() == "dumb":
        return False
    isatty = getattr(stream, "isatty", None)
    if not callable(isatty) or not isatty():
        return False
    _enable_windows_ansi()
    return True


@dataclass(frozen=True)
class CliStyler:
    """Formateador opcional de texto con códigos ANSI para terminal."""

    enabled: bool = False

    def _wrap(self, code: str, text: str) -> str:
        if not self.enabled:
            return text
        return f"{code}{text}{_RESET}"

    def bold(self, text: str) -> str:
        return self._wrap(_BOLD, text)

    def dim(self, text: str) -> str:
        return self._wrap(_DIM, text)

    def info(self, text: str) -> str:
        return self._wrap(_CYAN, text)

    def success(self, text: str) -> str:
        return self._wrap(_GREEN, text)

    def warn(self, text: str) -> str:
        return self._wrap(_YELLOW, text)

    def error(self, text: str) -> str:
        return self._wrap(_RED, text)


def create_cli_stylers(
    out_stream: TextIO,
    err_stream: TextIO,
    *,
    no_color: bool = False,
) -> tuple[CliStyler, CliStyler]:
    """Construye el par `(out_style, err_style)` respetando TTY, `NO_COLOR` y `--no-color`."""
    return (
        CliStyler(resolve_color_enabled(out_stream, no_color=no_color)),
        CliStyler(resolve_color_enabled(err_stream, no_color=no_color)),
    )
