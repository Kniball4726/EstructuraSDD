"""Sugerencias de corrección ante errores tipográficos usando `difflib`."""

from __future__ import annotations

from collections.abc import Iterable
from difflib import get_close_matches


def find_closest_match(token: str, candidates: Iterable[str], cutoff: float = 0.6) -> str | None:
    """Devuelve la coincidencia más cercana a `token` dentro de `candidates`, si existe."""
    cleaned = token.strip().lower()
    if not cleaned:
        return None
    matches = get_close_matches(cleaned, list(candidates), n=1, cutoff=cutoff)
    return matches[0] if matches else None


def format_suggestion(token: str, candidates: Iterable[str], cutoff: float = 0.6) -> str:
    """Formatea un sufijo ` ¿Quisiste decir '...'?` cuando hay una coincidencia probable."""
    match = find_closest_match(token, candidates, cutoff=cutoff)
    if match is None:
        return ""
    return f" ¿Quisiste decir '{match}'?"
