# Changelog

Todos los cambios relevantes de **sdd-scaffolder (`sdd-init`)** se documentan en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y este proyecto sigue [Semantic Versioning](https://semver.org/lang/es/).

## [1.4.2] - 2026-12-05

### Agregado
- **Selección interactiva de carpeta destino:** al ejecutar `sdd-init` en modo interactivo sin `--output`, el asistente ahora pregunta dónde crear el proyecto (`Enter` usa la carpeta por defecto, admite rutas relativas, `~` y rutas entrecomilladas al arrastrar una carpeta a la terminal).
- **Preferencia `output_dir` en `~/.sdd-init.toml`:** nuevo flag `-o` / `--output` en `sdd-init config` para fijar una carpeta destino por defecto reutilizada tanto en modo interactivo como no interactivo.

## [1.4.1] - 2026-12-05

### Agregado
- Pausa final (`Presiona Enter para salir...`) al terminar el flujo interactivo de `sdd-init` para que la ventana de consola no se cierre de golpe al ejecutar el binario standalone (sin afectar llamadas no interactivas, scripts ni pipes).

## [1.4.0] - 2026-12-05

### Agregado
- **Auditoría profunda en `status` y `doctor`:** validación de sintaxis JSON/TOML en archivos de configuración de IDEs/MCP (`opencode.json`, `.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json`, `.grok/config.toml`, `.codex/config.toml`) con fallos explícitos en `config_errors`, más advertencias (`warnings`) por specs sin tareas o marcadores placeholder sin completar (también en `--json`).
- **Preferencias de usuario (`~/.sdd-init.toml`) y subcomando `config`:** guarda y reutiliza tus IDEs, MCPs, tipo de desarrollo, stack y `src-dir` favoritos por defecto en modo interactivo y no interactivo (`sdd-init config --ide ... --preset ...`, `sdd-init config --reset`, personalizable con `SDD_INIT_CONFIG`).
- **Mantenimiento de MCPs (`remove-mcp` y `sync-mcp`):** elimina servidores MCP en todos los formatos nativos (JSON y TOML) y sincroniza la unión de servidores activos entre todos los IDEs de un mismo proyecto (ambos con `--dry-run`).
- **Autocompletado de shell (`completion`):** genera scripts sin dependencias externas para `bash`, `zsh` y `powershell` (`sdd-init completion powershell|bash|zsh`).

## [1.3.0] - 2026-12-05

### Agregado
- **Scaffolding nativo por lenguaje (`--preset`):** 8 perfiles soportados (`generic`, `python`, `node`, `go`, `rust`, `java`, `dotnet`, `php`) mediante el subpaquete modular `sdd_scaffolder/stack_builders/` y 26 plantillas externas `.tmpl`, generando archivos de proyecto, código base, pruebas smoke y `.gitignore` propios de cada stack.
- **Perfiles ortogonales de tipo de desarrollo (`--type`):** 6 tipos (`general`, `api`, `web`, `microservice`, `desktop`, `cli`) en `sdd_scaffolder/app_types.py` que enriquecen `constitution.md`, `spec.md`, `plan.md` y `tasks.md` con principios arquitectónicos, RNFs, capas recomendadas y enfoque de pruebas. Disponible en `init` (interactivo y por flag), `add-spec` y `list`.

### Cambiado
- Retirada la opción `--git` y la pregunta interactiva de `git init` del CLI para simplificar el flujo interactivo y evitar fallos locales de entorno Git (la API Python `ScaffoldConfig.init_git` se conserva por retrocompatibilidad).

### Corregido
- Compatibilidad de los menús interactivos en consolas Windows CMD (`cp850`) reemplazando guiones largos `—` por `-`.
- Decodificación explícita UTF-8 (`errors="replace"`) en `git_ops.py` para usos programáticos.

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

[1.4.1]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.4.0...v1.4.1
[1.4.0]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.2.1...v1.3.0
[1.2.1]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.1.1...v1.2.0
[1.1.1]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.0.3...v1.1.0
[1.0.3]: https://github.com/Kniball4726/EstructuraSDD/compare/v1.0.0...v1.0.3
[1.0.0]: https://github.com/Kniball4726/EstructuraSDD/releases/tag/v1.0.0
