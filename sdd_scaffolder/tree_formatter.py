"""Formateador visual de árbol para mostrar la estructura generada."""

from __future__ import annotations

from pathlib import Path

_COLLAPSED_DIRS = frozenset({".git"})


def _supports_unicode(encoding: str | None) -> bool:
    """Indica si la codificación de salida soporta conectores Unicode de árbol."""
    if not encoding:
        return False
    try:
        "├── └── │".encode(encoding)
    except (LookupError, UnicodeEncodeError):
        return False
    return True


def format_directory_tree(root: Path, encoding: str | None = "utf-8") -> str:
    """Renderiza recursivamente el árbol de carpetas y archivos de `root`."""
    use_unicode = _supports_unicode(encoding)
    branch_mid = "├── " if use_unicode else "|-- "
    branch_end = "└── " if use_unicode else "\\-- "
    vertical = "│   " if use_unicode else "|   "
    spacer = "    "

    lines = [f"{root.name}/"]

    def _walk(current: Path, prefix: str) -> None:
        entries = sorted(
            current.iterdir(),
            key=lambda p: (not p.is_dir(), p.name.lower()),
        )
        for index, entry in enumerate(entries):
            is_last = index == len(entries) - 1
            connector = branch_end if is_last else branch_mid
            suffix = "/" if entry.is_dir() else ""
            lines.append(f"{prefix}{connector}{entry.name}{suffix}")
            if entry.is_dir() and entry.name not in _COLLAPSED_DIRS:
                next_prefix = prefix + (spacer if is_last else vertical)
                _walk(entry, next_prefix)

    _walk(root, "")
    return "\n".join(lines)
