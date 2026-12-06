# Roadmap

Hoja de ruta pública de **sdd-scaffolder (`sdd-init`)**. Las prioridades pueden ajustarse según el feedback de la comunidad en [GitHub Issues](https://github.com/Kniball4726/EstructuraSDD/issues).

---

## Completado (`v1.0.0` – `v1.4.0`)

- Scaffolding multi-IDE para 8 entornos (`opencode`, `antigravity`, `spec-kit`, `claude-code`, `cursor`, `vscode-copilot`, `codex`, `grok`).
- Scaffolding nativo para 8 stacks de programación (`generic`, `python`, `node`, `go`, `rust`, `java`, `dotnet`, `php`) y plantillas externas personalizables (`--templates-dir`).
- Perfiles ortogonales de tipo de desarrollo (`--type`: `general`, `api`, `web`, `microservice`, `desktop`, `cli`) integrados en `constitution.md`, `spec.md`, `plan.md` y `tasks.md`.
- Gestión completa de servidores MCP (`add-mcp`, `remove-mcp`, `sync-mcp`) con renderizado y fusión nativa por IDE.
- Preferencias de usuario en `~/.sdd-init.toml` (`config`), autocompletado de shell (`completion bash|zsh|powershell`) y auditoría profunda en `status`/`doctor` (validación JSON/TOML, tareas y placeholders).
- Arquitectura modular acíclica (SRP), linting con `ruff` en CI, binarios multiplataforma con `SHA256SUMS.txt` y publicación automatizada en PyPI.

---

## Próximos hitos (`v1.5.x+`)

- **Soporte para nuevos entornos agénticos** (ej. Windsurf, Cline, Zed AI) siguiendo la arquitectura de `builders/`.
- **Packs de plantillas compartibles:** cargar conjuntos de plantillas SDD desde repositorios o paquetes corporativos reutilizables.
- **Integración con hooks de Git (pre-commit):** verificación opcional de salud SDD (`sdd-init doctor`) antes de commits o PRs.

---

¿Tienes una propuesta para el roadmap? Abre un issue en [GitHub Issues](https://github.com/Kniball4726/EstructuraSDD/issues) describiendo el caso de uso.
