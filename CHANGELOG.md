# Changelog

Todos los cambios relevantes de **sdd-scaffolder (`sdd-init`)** se documentan en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y este proyecto sigue [Semantic Versioning](https://semver.org/lang/es/).

## [1.2.1] - 2026-12-05

### Agregado
- Enlace de apoyo en Cafecito (`https://cafecito.app/kniball4726`) en `.github/FUNDING.yml`, metadatos `Funding` de `pyproject.toml` (PyPI) y sección **Apoya el proyecto** en `README.md`.

## [1.2.0] - 2026-12-05

### Agregado
- Fuente única de versión (`sdd_scaffolder/_version.py`) conectada dinámicamente en `pyproject.toml`, expuesta en `sdd_scaffolder.__version__` y en el flag `sdd-init --version` (`-V`).
- Subcomandos para extender proyectos SDD existentes sin sobrescribir trabajo previo:
  - `sdd-init add-ide` (con opción `--force` y `--dry-run`).
  - `sdd-init add-mcp` (fusión nativa en `opencode.json`, `.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json` y `.grok/config.toml` preservando servidores propios).
- Subcomando `sdd-init list` para consultar en tabla los IDEs, perfiles y servidores MCP soportados.
- Banner de bienvenida compacto en menús interactivos y `list` (con degradación automática a ASCII/terminal angosta y flag `--no-banner`).
- Modo `--dry-run` en `init`, `add-ide` y `add-mcp` para previsualizar cambios sin escribir en disco.
- Salida estructurada `--json` en `status` y `doctor`.
- Colores ANSI sin dependencias externas respetando TTY, `NO_COLOR`, `TERM=dumb` y `--no-color`.
- Asistente interactivo completo con prompts de perfil de stack (`preset`) e inicialización Git, más bloque de **Próximos pasos** al finalizar.
- Sugerencias de corrección ante errores tipográficos (`difflib`) en IDEs, MCPs, perfiles y subcomandos.
- Linting automático con `ruff` en CI y validación de coincidencia entre tag `vX.Y.Z` y versión del paquete en CD.
- Normalización de saltos de línea mediante `.gitattributes` y documentación completa del proyecto (`CHANGELOG.md`, `.github/*`, `docs/*`).

### Cambiado
- Refactorización modular por capas acíclicas (SRP) en todo `sdd_scaffolder/`: subpaquete `builders/`, separación de `cli_parsers`/`cli_extension_parsers`, `cli_init_command`/`cli_extension_commands`/`cli_inspect_commands`, `doctor_models`/`doctor_report`, `spec_templates`, `mcp_renderers`/`mcp_merger` y `project_discovery`.
- En CD (`release.yml`), `publish-pypi` ahora depende de `build` para publicar solo tras verificar los 3 binarios.
- Portada de `README.md` orientada a instalación rápida desde PyPI y GitHub Releases.

## [1.1.1] - 2026-12-05

### Corregido
- Compatibilidad de `McpServerDef` con Python 3.11 usando `field(default_factory=...)` en lugar de `MappingProxyType({})` directo.
- Job `Publish GitHub Release` en `.github/workflows/release.yml`: agregado `--repo` / `GH_REPO`, permisos explícitos y subida idempotente (`gh release upload --clobber` si el release ya existe).
- Job `Publish to PyPI`: agregado `skip-existing: true` y `contents: read` para permitir re-ejecuciones limpias del workflow.

## [1.1.0] - 2026-12-05

### Agregado
- Catálogo de servidores MCP (`filesystem`, `github`, `context7`, `memory`, `sqlite`, `postgres`) con renderizado nativo por IDE (`--mcp`).
- Subcomandos de auditoría `status` y `doctor`.
- Publicación automatizada en PyPI mediante Trusted Publishing (OIDC).

## [1.0.3] - 2026-12-05

### Agregado
- Licencia MIT, badges de CI/Release en `README.md` y marcadores multiplataforma en `pyproject.toml`.

## [1.0.0] - 2026-12-05

### Agregado
- Versión inicial de `sdd-scaffolder` con soporte para 8 IDEs/agentes (`opencode`, `antigravity`, `spec-kit`, `claude-code`, `cursor`, `vscode-copilot`, `codex`, `grok`), perfiles `generic`/`python`/`node`, subcomando `add-spec`, soporte `--git`, plantillas externas `.tmpl`, CI multiplataforma y compilación standalone con PyInstaller.

[1.2.1]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.1.1...v1.2.0
[1.1.1]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.0.3...v1.1.0
[1.0.3]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.0.0...v1.0.3
[1.0.0]: https://github.com/Kniball4726/EstructuraSDD/releases/tag/v1.0.0
