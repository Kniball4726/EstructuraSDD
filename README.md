# sdd-scaffolder (`sdd-init`)

[![PyPI](https://img.shields.io/pypi/v/sdd-scaffolder.svg)](https://pypi.org/project/sdd-scaffolder/)
[![CI](https://github.com/Kniball4726/EstructuraSDD/actions/workflows/ci.yml/badge.svg)](https://github.com/Kniball4726/EstructuraSDD/actions/workflows/ci.yml)
[![Release](https://github.com/Kniball4726/EstructuraSDD/actions/workflows/release.yml/badge.svg)](https://github.com/Kniball4726/EstructuraSDD/actions/workflows/release.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Cafecito](https://img.shields.io/badge/Cafecito-Invitame%20un%20caf%C3%A9-FF813F.svg)](https://cafecito.app/kniball4726)

CLI en Python (sin dependencias externas en ejecución) para crear, extender y auditar proyectos con estructura **Spec-Driven Development (SDD)** adaptada a **8 IDEs/agentes**, con perfiles por stack, servidores MCP nativos y binarios standalone para Windows, Linux y macOS.

---

## Instalación rápida

### Opción 1: Desde PyPI (recomendada)

Con `pip`:

```bash
pip install sdd-scaffolder
```

O aislado con `pipx`:

```bash
pipx install sdd-scaffolder
```

Comprueba la instalación:

```bash
sdd-init --version
```

*(También queda disponible el alias corto `sdd`.)*

### Opción 2: Binario standalone sin instalar Python

Descarga el ejecutable correspondiente a tu sistema operativo desde [GitHub Releases](https://github.com/Kniball4726/EstructuraSDD/releases/latest):

- **Windows (x64):** `sdd-init-windows-x64.exe`
- **Linux (x64):** `sdd-init-linux-x64`
- **macOS (arm64):** `sdd-init-macos-arm64`

---

## Uso del CLI

### 1. Crear un proyecto en modo interactivo

Abre tu terminal en la carpeta destino y ejecuta:

```bash
sdd-init
```

El asistente te guiará paso a paso:
1. **Nombre del proyecto** (ej. `mi-proyecto-sdd`).
2. **Carpeta destino** (cuando no se pasa `--output`; puedes escribir una ruta, arrastrar una carpeta a la terminal o pulsar **Enter** para usar tu carpeta guardada o el directorio actual).
3. **IDE(s) o agente(s)** (puedes elegir varios separados por coma, ej. `1,2,7`, o `all`, o **Enter** para OpenCode por defecto).
4. **Servidores MCP opcionales** (cuando alguno de los IDEs elegidos gestiona MCP a nivel de proyecto).
5. **Tipo de desarrollo (`--type`)** (`general`, `api`, `web`, `microservice`, `desktop` o `cli`; Enter = `general`), que adapta las guías arquitectónicas de `constitution.md`, `spec.md`, `plan.md` y `tasks.md`.
6. **Perfil de stack (`--preset`)** (`generic`, `python`, `node`, `go`, `rust`, `java`, `dotnet` o `php`; Enter = `generic`), que además genera el scaffolding inicial del lenguaje elegido.

Al finalizar, muestra el árbol generado y un resumen de **Próximos pasos** adaptado al IDE elegido.

### 2. Crear un proyecto directamente con flags

```bash
# Elegir IDEs + servidores MCP + tipo de desarrollo + stack de lenguaje
sdd-init mi-api --ide opencode,antigravity --mcp filesystem,context7,github --type api --preset python

# Combinar varios IDEs en un proyecto web TypeScript
sdd-init mi-web --ide opencode,antigravity,codex --type web --preset node

# Microservicio en Go
sdd-init svc-pagos --ide claude-code --type microservice --preset go

# Crear en otra ruta y con carpeta de código personalizada
sdd-init mi-app --ide grok --mcp filesystem,postgres --output ./proyectos --src-dir app

# Usar una carpeta propia de plantillas .tmpl para sobrescribir las base
sdd-init mi-app --templates-dir ./mis-plantillas-sdd

# Sobrescribir si la carpeta del proyecto ya existe
sdd-init mi-app --force

# Vista previa segura sin escribir en disco (también disponible en add-ide y add-mcp)
sdd-init mi-app --ide all --dry-run

# Listar todos los IDEs, perfiles y servidores MCP disponibles
sdd-init list
```

### 3. Agregar nuevas iteraciones en `specs/` (`add-spec`)

Cuando termines `specs/001/` y quieras abrir la siguiente iteración (`002/`, `003/`, ...):

```bash
# Desde dentro del proyecto
sdd-init add-spec --title "Autenticación de usuarios"

# O indicando la ruta desde fuera
sdd-init add-spec ./mi-api --title "Módulo de pagos" --preset python
```

### 4. Agregar nuevos IDEs a un proyecto existente (`add-ide`)

Suma soporte para otro IDE/agente sin perder archivos ya creados (usa `--force` si deseas sobrescribir archivos existentes de ese IDE):

```bash
# Modo directo
sdd-init add-ide ./mi-api --ide cursor,claude-code --mcp filesystem,context7

# Modo interactivo dentro del proyecto
sdd-init add-ide
```

### 5. Gestionar servidores MCP en un proyecto existente (`add-mcp`, `remove-mcp`, `sync-mcp`)

Fusiona, elimina o sincroniza servidores MCP en los archivos nativos de los IDEs detectados (`opencode.json`, `.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json`, `.grok/config.toml`) preservando tus servidores personalizados:

```bash
# Agregar servidores MCP a los IDEs compatibles del proyecto
sdd-init add-mcp ./mi-api --mcp github,postgres

# Limitar a IDEs concretos
sdd-init add-mcp ./mi-api --mcp sqlite --ide opencode,cursor

# Eliminar uno o más servidores MCP (admite --dry-run)
sdd-init remove-mcp ./mi-api --mcp postgres

# Sincronizar la unión de MCPs activos entre todos los IDEs del proyecto
sdd-init sync-mcp ./mi-api
```

### 6. Preferencias personales (`config`) y autocompletado de shell (`completion`)

```bash
# Guardar tus valores por defecto en ~/.sdd-init.toml (incluyendo carpeta destino)
sdd-init config --output ~/Proyectos --ide opencode,antigravity --mcp filesystem,context7 --type api --preset python

# Consultar o restablecer preferencias
sdd-init config
sdd-init config --reset

# Activar autocompletado con Tab
eval "$(sdd-init completion bash)"                                        # Bash
eval "$(sdd-init completion zsh)"                                         # Zsh
sdd-init completion powershell | Out-String | Invoke-Expression           # PowerShell
```

### 7. Auditar un proyecto existente (`status` / `doctor`)

Valida estructura SDD, sintaxis JSON/TOML de archivos de configuración, avance de tareas y placeholders pendientes:

```bash
# Resumen informativo: IDEs detectados, archivos faltantes y avance de tareas
sdd-init status ./mi-api

# Auditoría estricta (retorna código 1 si falta algún archivo clave SDD)
sdd-init doctor ./mi-api

# Salida estructurada en JSON (ideal para pipelines CI o agentes)
sdd-init doctor ./mi-api --json
```

*(Todos los comandos respetan `NO_COLOR`, aceptan `--no-color` para desactivar colores ANSI y `--no-banner` para ocultar el banner de bienvenida en los menús interactivos y en `list`.)*

### 8. Ayuda y versión

```bash
sdd-init --version
sdd-init --help
sdd-init add-spec --help
sdd-init add-ide --help
sdd-init add-mcp --help
sdd-init doctor --help
```

---

## IDEs y agentes soportados (`--ide`)

| # | Clave `--ide` | Entorno | Scaffolding específico generado |
| --- | --- | --- | --- |
| 1 | `opencode` | **OpenCode** *(por defecto)* | `.opencode/commands/` (`/spec`, `/plan`, `/tasks`, `/implement`), `.agents/skills/`, `opencode.json` (MCP) |
| 2 | `antigravity` | **Antigravity** | `GEMINI.md`, `.agents/rules/sdd.md`, `.agents/skills/sdd-workflow/SKILL.md` |
| 3 | `spec-kit` | **GitHub Spec Kit** | `.specify/memory/constitution.md`, `.specify/templates/`, `.specify/scripts/`, `.github/prompts/speckit.*.prompt.md` |
| 4 | `claude-code` | **Claude Code** | `CLAUDE.md`, `.claude/commands/`, `.claude/skills/sdd-workflow/SKILL.md`, `.mcp.json` |
| 5 | `cursor` | **Cursor** | `.cursor/rules/sdd.mdc`, `.cursor/mcp.json` |
| 6 | `vscode-copilot` | **VS Code + GitHub Copilot** | `.github/copilot-instructions.md`, `.github/prompts/`, `.vscode/mcp.json` |
| 7 | `codex` | **ChatGPT / Codex** | `.codex/config.toml`, `.agents/skills/sdd-workflow/SKILL.md`, `AGENTS.md` |
| 8 | `grok` | **Grok** | `GROK.md`, `.grok/config.toml`, `.grok/rules/sdd.md`, `.grok/skills/sdd-workflow/SKILL.md` |

- **Servidores MCP (`--mcp`):** `filesystem`, `github`, `context7`, `memory`, `sqlite`, `postgres` (o `all` / `none`).

---

## Tipos de desarrollo soportados (`--type`)

Ortogonal al lenguaje elegido, `--type` adapta `docs/constitution.md`, `specs/<NNN>/spec.md`, `plan.md` y `tasks.md` al tipo de software:

| # | Clave `--type` | Tipo | Enfoque SDD inyectado |
| --- | --- | --- | --- |
| 1 | `general` *(defecto)* | **General** | Estructura SDD abierta y desacoplada |
| 2 | `api` | **API (REST / GraphQL / RPC)** | Contratos, validación en frontera, auth y pruebas de contrato |
| 3 | `web` | **Aplicación Web** | Componentes/estado, accesibilidad (WCAG), responsive y E2E |
| 4 | `microservice` | **Microservicio** | Bounded context, idempotencia, healthchecks y observabilidad |
| 5 | `desktop` | **Aplicación de Escritorio** | UI desacoplada, persistencia local, offline-first y empaquetado |
| 6 | `cli` | **CLI / Librería** | Contratos de flags, códigos de salida, TTY/pipes y API pública |

---

## Stacks de programación soportados (`--preset`)

Al elegir un stack distinto de `generic`, `sdd-init` genera también su configuración y código de arranque nativo dentro del proyecto SDD:

| # | Clave `--preset` | Stack | Scaffolding de lenguaje generado |
| --- | --- | --- | --- |
| 1 | `generic` *(defecto)* | Abierto / agnóstico | Solo estructura SDD (`src/` y `tests/` vacíos) |
| 2 | `python` | **Python 3.11+** | `pyproject.toml`, `src/<paquete>/__init__.py`, `main.py`, `tests/test_smoke.py` |
| 3 | `node` | **Node.js 20+ / TypeScript** | `package.json`, `tsconfig.json`, `src/index.ts`, `tests/index.test.ts` |
| 4 | `go` | **Go 1.22+** | `go.mod`, `cmd/<app>/main.go`, `internal/app/app.go`, `app_test.go` |
| 5 | `rust` | **Rust 2021+ / Cargo** | `Cargo.toml`, `src/lib.rs`, `src/main.rs`, `tests/integration_test.rs` |
| 6 | `java` | **Java 21+ / Maven** | `pom.xml`, `src/main/java/.../App.java`, `src/test/java/.../AppTest.java` |
| 7 | `dotnet` | **.NET 8+ / C#** | `src/<App>/<App>.csproj`, `Program.cs`, `tests/<App>.Tests/` (xUnit) |
| 8 | `php` | **PHP 8.3+ / Composer** | `composer.json` (PSR-4), `src/App.php`, `tests/AppTest.php` |

---

## Estructura base común generada

```text
<nombre-del-proyecto>/
├── <carpetas y archivos del IDE/agente elegido>
├── docs/constitution.md   (o .specify/memory/constitution.md en spec-kit)
├── specs/
│   └── 001/
│       ├── plan.md
│       ├── spec.md
│       └── tasks.md
├── src/
│   └── .gitkeep
├── tests/
│   └── .gitkeep
├── .gitignore
├── AGENTS.md
└── MEMORY.md
```

---

## CI/CD y Releases multiplataforma

- **CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)):** corre `ruff check`, la suite de pruebas y smoke tests completos en **Windows, Ubuntu y macOS** con Python **3.11, 3.12 y 3.13**.
- **CD / Release ([`.github/workflows/release.yml`](.github/workflows/release.yml)):** al publicar un tag `vX.Y.Z`:
  1. Ejecuta las pruebas y valida que el tag coincide con `sdd_scaffolder.__version__`.
  2. Compila y verifica los binarios standalone para **Windows**, **Linux** y **macOS**.
  3. Publica el **GitHub Release** con los binarios y `SHA256SUMS.txt`.
  4. Publica el paquete en **PyPI** mediante *Trusted Publishing (OIDC)* (cuando la variable `ENABLE_PYPI=true` está activa).

Para publicar una nueva versión: actualiza `__version__` en `sdd_scaffolder/_version.py`, haz commit/push y crea el tag:

```bash
git tag v1.2.0
git push origin master v1.2.0
```

---

## Desarrollo y compilación local

### Arquitectura modular del paquete

`sdd_scaffolder/` sigue una arquitectura por capas acíclica y módulos pequeños de responsabilidad única (SRP):

- **Dominio y catálogos:** `config.py`, `app_types.py`, `presets.py`, `ide_profiles.py`, `mcp_catalog.py`, `validators.py`, `suggestions.py`
- **Plantillas y renderizado:** `template_loader.py`, `templates.py`, `spec_templates.py`, `mcp_renderers.py`, `mcp_merger.py`
- **Constructores por IDE y Stack:** `builders/` (`context.py`, `prompts.py`, `agent_clis.py`, `editor_suites.py`), `ide_builders.py`, `stack_builders/` (`context.py`, `scripting_stacks.py`, `compiled_stacks.py`), `blueprint.py`
- **Servicios de proyecto:** `project_discovery.py`, `generator.py`, `specs.py`, `doctor.py`, `doctor_models.py`, `doctor_checks.py`, `doctor_report.py`, `ide_extension.py`, `mcp_targets.py`, `mcp_extension.py`, `mcp_ops.py`, `mcp_sync.py`, `user_prefs.py`, `git_ops.py`
- **Capa CLI y presentación:** `cli.py`, `cli_parser_helpers.py`, `cli_parsers.py`, `cli_extension_parsers.py`, `cli_mcp_parsers.py`, `cli_init_resolver.py`, `cli_init_command.py`, `cli_extension_commands.py`, `cli_mcp_commands.py`, `cli_inspect_commands.py`, `cli_config_command.py`, `cli_completion.py`, `cli_prompts.py`, `cli_banner.py`, `cli_presentation.py`, `cli_style.py`, `tree_formatter.py`

### Entorno local

```bash
git clone https://github.com/Kniball4726/EstructuraSDD.git
cd EstructuraSDD
python -m venv .venv
```

Activa el entorno virtual (`.venv\Scripts\activate` en Windows o `source .venv/bin/activate` en Linux/macOS) e instala en modo editable:

```bash
pip install -e .
```

### Ejecutar pruebas y linter

```bash
python -m unittest discover -s tests -v
ruff check sdd_scaffolder tests scripts create_sdd.py
```

### Compilar el binario standalone localmente

```bash
pip install pyinstaller setuptools
python scripts/build_binary.py
```

El ejecutable verificado quedará en `dist/sdd-init` (o `dist\sdd-init.exe` en Windows).

---

## Documentación y comunidad

- **Instalación avanzada y verificación SHA-256:** [docs/INSTALL.md](docs/INSTALL.md)
- **Historial de cambios:** [CHANGELOG.md](CHANGELOG.md)
- **Hoja de ruta:** [docs/ROADMAP.md](docs/ROADMAP.md)
- **Cómo contribuir:** [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- **Soporte y preguntas frecuentes:** [.github/SUPPORT.md](.github/SUPPORT.md)
- **Política de seguridad:** [.github/SECURITY.md](.github/SECURITY.md)
- **Código de conducta:** [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)

---

## Apoya el proyecto

Si `sdd-init` te ahorra tiempo en tu flujo de desarrollo, puedes apoyar su mantenimiento dejando una estrella en GitHub, contribuyendo con mejoras o invitándome un café:

[![Invitame un café en cafecito.app](https://cdn.cafecito.app/imgs/buttons/button_5.svg)](https://cafecito.app/kniball4726)

