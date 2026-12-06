# Roadmap

Hoja de ruta pública de **sdd-scaffolder (`sdd-init`)**. Las prioridades pueden ajustarse según el feedback de la comunidad en [GitHub Issues](https://github.com/Kniball4726/EstructuraSDD/issues).

---

## Completado (`v1.0.0` – `v1.3.0`)

- Scaffolding multi-IDE para 8 entornos (`opencode`, `antigravity`, `spec-kit`, `claude-code`, `cursor`, `vscode-copilot`, `codex`, `grok`).
- Scaffolding nativo para 8 stacks de programación (`generic`, `python`, `node`, `go`, `rust`, `java`, `dotnet`, `php`) y plantillas externas personalizables (`--templates-dir`).
- Perfiles ortogonales de tipo de desarrollo (`--type`: `general`, `api`, `web`, `microservice`, `desktop`, `cli`) integrados en `constitution.md`, `spec.md`, `plan.md` y `tasks.md`.
- Catálogo de servidores MCP (`filesystem`, `github`, `context7`, `memory`, `sqlite`, `postgres`) con renderizado y fusión nativa por IDE.
- Ciclo completo de proyecto: `init`, `add-spec`, `add-ide`, `add-mcp`, `status`, `doctor`, `list`, `--dry-run`, `--json`, `--version`, banner adaptativo, color ANSI respetando `NO_COLOR` y sugerencias ante typos.
- Arquitectura modular acíclica (SRP), linting con `ruff` en CI, binarios multiplataforma con `SHA256SUMS.txt` y publicación automatizada en PyPI.

---

## Corto plazo (`v1.4.x`)

- **Autocompletado de shell:** comando `sdd-init completion bash|zsh|powershell` sin dependencias externas.
- **Gestión inversa de extensiones:** subcomandos `remove-mcp` y `sync-mcp` para mantener alineados los servidores MCP entre todos los IDEs del proyecto.
- **Auditoría extendida en `doctor`:** validación de sintaxis JSON/TOML de los archivos MCP configurados y chequeo de specs sin tareas definidas.

---

## Mediano plazo (`v1.5.x+`)

- **Soporte para nuevos entornos agénticos** (ej. Windsurf, Cline, Zed AI) siguiendo la arquitectura de `builders/`.
- **Archivo de configuración de usuario (`~/.sdd-init.toml`):** guardar IDE(s), preset y MCPs preferidos por defecto para acelerar la creación de proyectos.
- **Packs de plantillas compartibles:** cargar conjuntos de plantillas SDD desde repositorios o paquetes corporativos reutilizables.
- **Integración con hooks de Git (pre-commit):** verificación opcional de salud SDD (`sdd-init doctor`) antes de commits o PRs.

---

¿Tienes una propuesta para el roadmap? Abre un issue en [GitHub Issues](https://github.com/Kniball4726/EstructuraSDD/issues) describiendo el caso de uso.
