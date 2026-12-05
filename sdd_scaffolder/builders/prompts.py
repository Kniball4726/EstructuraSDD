"""Definiciones y renderizado de prompts/comandos SDD reutilizados por múltiples IDEs."""

from __future__ import annotations

from pathlib import Path

from ..template_loader import render_ide_template
from .context import BuilderContext

PromptDef = tuple[str, str, str]

SDD_PHASE_PROMPTS: tuple[PromptDef, ...] = (
    (
        "spec",
        "Redacta o refina una especificación SDD en specs/<NNN>/spec.md",
        "Revisa `AGENTS.md` y `$constitution_path`. Completa `specs/<NNN>/spec.md` con "
        "objetivos, no objetivos, requisitos verificables y criterios de aceptación sin implementar código aún.",
    ),
    (
        "plan",
        "Diseña el plan técnico en specs/<NNN>/plan.md",
        "Lee `$constitution_path`, `MEMORY.md` y `specs/<NNN>/spec.md`. Diseña la arquitectura "
        "modular en `$src_dir/`, contratos e interfaces y estrategia de pruebas en `specs/<NNN>/plan.md`.",
    ),
    (
        "tasks",
        "Desglosa specs/<NNN>/plan.md en tareas verificables",
        "Convierte `specs/<NNN>/plan.md` en una lista ordenada de tareas atómicas y testeables "
        "dentro de `specs/<NNN>/tasks.md`, incluyendo refactorización modular y actualización de `MEMORY.md`.",
    ),
    (
        "implement",
        "Implementa las tareas de specs/<NNN>/tasks.md con pruebas",
        "Ejecuta las tareas de `specs/<NNN>/tasks.md` dentro de `$src_dir/`, crea pruebas en `tests/`, "
        "verifica que pasen en verde, refactoriza y registra decisiones en `MEMORY.md`.",
    ),
)

SPECKIT_PROMPTS: tuple[PromptDef, ...] = (
    (
        "speckit.constitution",
        "Define o actualiza la constitución del proyecto en .specify/memory/constitution.md",
        "Actualiza `.specify/memory/constitution.md` con principios no negociables, stack, "
        "límites arquitectónicos y criterios de calidad del proyecto.",
    ),
    (
        "speckit.specify",
        "Genera specs/<NNN>/spec.md a partir de requisitos de negocio",
        "Redacta `specs/<NNN>/spec.md` enfocándote en el qué y el porqué: historias de usuario, "
        "requisitos funcionales/no funcionales y criterios de aceptación medibles.",
    ),
    (
        "speckit.plan",
        "Genera el plan técnico en specs/<NNN>/plan.md",
        "Traduce `specs/<NNN>/spec.md` en un diseño técnico dentro de `specs/<NNN>/plan.md` "
        "alineado con `.specify/memory/constitution.md` y `$src_dir/`.",
    ),
    (
        "speckit.tasks",
        "Genera el checklist de tareas en specs/<NNN>/tasks.md",
        "Desglosa `specs/<NNN>/plan.md` en tareas incrementales y verificables en `specs/<NNN>/tasks.md`.",
    ),
    (
        "speckit.implement",
        "Ejecuta el checklist de specs/<NNN>/tasks.md",
        "Implementa las tareas definidas en `specs/<NNN>/tasks.md` dentro de `$src_dir/`, "
        "ejecuta las pruebas en `tests/` y actualiza `MEMORY.md`.",
    ),
)


def render_prompt_files(
    prompts: tuple[PromptDef, ...],
    template_name: str,
    target_dir: Path,
    extension: str,
    ctx: BuilderContext,
) -> list[tuple[Path, str]]:
    """Renderiza una colección de comandos/prompts en la carpeta objetivo."""
    rendered: list[tuple[Path, str]] = []
    for name, description, raw_instructions in prompts:
        instructions = raw_instructions.replace("$src_dir", ctx.src_dir).replace(
            "$constitution_path", ctx.constitution_path
        )
        content = render_ide_template(
            template_name,
            {"description": description, "instructions": instructions},
            ctx.templates_dir,
        )
        rendered.append((target_dir / f"{name}{extension}", content))
    return rendered
