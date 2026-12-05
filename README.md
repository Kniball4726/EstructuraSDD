# Generador de Scaffolding SDD

[![CI](https://github.com/Kniball4726/EstructuraSDD/actions/workflows/ci.yml/badge.svg)](https://github.com/Kniball4726/EstructuraSDD/actions/workflows/ci.yml)
[![Release](https://github.com/Kniball4726/EstructuraSDD/actions/workflows/release.yml/badge.svg)](https://github.com/Kniball4726/EstructuraSDD/actions/workflows/release.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Automatización en Python (sin dependencias externas en ejecución) para crear proyectos con estructura **Spec-Driven Development (SDD)** adaptada a 8 IDEs/agentes, con perfiles por stack, soporte Git, generación secuencial de nuevas specs y compilación a ejecutable `.exe`.

---

## Guía paso a paso en CMD (Windows)

Sigue estos pasos en orden desde **CMD (Símbolo del sistema)** ubicado en la raíz de este repositorio (`C:\Users\glrd4\Desktop\EstructuraSDD`):

### Paso 1: Crear y activar el entorno virtual (`.venv`)

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

> **Si usas PowerShell en lugar de CMD:**
> ```powershell
> python -m venv .venv
> .\.venv\Scripts\Activate.ps1
> ```
> Verás el prefijo `(.venv)` al inicio de la línea cuando esté activo.

### Paso 2: Instalar dependencias y generar `requirements.txt`

Si ya tienes `requirements.txt`, instala todo con:

```bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Si estás armando el entorno desde cero (o instalaste paquetes nuevos) y quieres generar o actualizar `requirements.txt`:

```bat
pip install pyinstaller setuptools
pip freeze > requirements.txt
```

### Paso 3: Crear el archivo ejecutable standalone (`dist\sdd-init.exe`)

Puedes compilar y verificar automáticamente el ejecutable con el script multiplataforma del repositorio:

```bat
python scripts\build_binary.py
```

O ejecutar PyInstaller directamente incluyendo la carpeta de plantillas externas (`template_files`):

```bat
pyinstaller --onefile --name sdd-init --add-data "sdd_scaffolder\template_files;sdd_scaffolder\template_files" create_sdd.py
```

Al terminar, el ejecutable quedará en:

```text
dist\sdd-init.exe
```

> **Importante:** el parámetro `--add-data "sdd_scaffolder\template_files;sdd_scaffolder\template_files"` es obligatorio para que el `.exe` empaquete las plantillas `.tmpl` de todos los IDEs y perfiles.

*(Alternativa sin compilar `.exe`: instalar el comando editable dentro del entorno con `pip install -e .` para tener `sdd-init` y `sdd`.)*

---

## Cómo utilizar el CLI correctamente (paso a paso)

### 1. Crear un proyecto en modo interactivo (recomendado)

1. Abre **CMD** o **PowerShell** en la carpeta donde quieras crear tu nuevo proyecto.
2. Ejecuta el ejecutable (o `python create_sdd.py`):
   ```bat
   C:\Users\glrd4\Desktop\EstructuraSDD\dist\sdd-init.exe
   ```
   *(Si agregaste `dist\` a tu `PATH` de Windows, basta con escribir `sdd-init`.)*
3. **Ingresa el nombre del proyecto** cuando te lo pida (por ejemplo `mi-proyecto-sdd`) y presiona **Enter**.
4. **Elige el IDE o agente** con el que vas a trabajar escribiendo su número (o varios separados por coma, ej. `1,2,7`, o `all` para todos, o **Enter** para OpenCode por defecto).
5. **Elige servidores MCP opcionales** (si seleccionaste un IDE con configuración MCP de proyecto como OpenCode, Claude Code, Cursor, VS Code o Grok): escribe números separados por coma (ej. `1,3`) o presiona **Enter** para dejar solo el ejemplo deshabilitado.
6. Revisa el árbol generado en consola y entra a tu carpeta con `cd mi-proyecto-sdd`.

### 2. Crear un proyecto directamente con parámetros (sin preguntas)

```bat
:: Elegir IDE + servidores MCP + perfil de stack + inicializar Git
sdd-init mi-api --ide opencode,antigravity --mcp filesystem,context7,github --preset python --git

:: Combinar varios IDEs en el mismo repositorio
sdd-init mi-web --ide opencode,antigravity,codex --preset node --git

:: Crear en una ruta de destino específica y con carpeta de código personalizada
sdd-init mi-app --ide grok --mcp filesystem,postgres --output C:\Proyectos --src-dir app

:: Sobrescribir plantillas usando una carpeta propia de archivos .tmpl
sdd-init mi-app --templates-dir C:\mis-plantillas-sdd

:: Sobrescribir si la carpeta del proyecto ya existe
sdd-init mi-app --force
```

### 3. Agregar nuevas iteraciones en `specs/` (`002/`, `003/`, ...)

Cuando termines la especificación `001/` y quieras abrir la siguiente iteración:

1. Ubícate dentro de la carpeta del proyecto (o pasa la ruta como argumento).
2. Ejecuta `add-spec`:
   ```bat
   :: Desde dentro del proyecto
   sdd-init add-spec --title "Autenticación de usuarios"

   :: O indicando la ruta desde fuera
   sdd-init add-spec C:\Proyectos\mi-api --title "Módulo de pagos" --preset python
   ```
3. El CLI detectará el último número en `specs/` y creará automáticamente `specs/002/` (o `003/`, etc.) con `spec.md`, `plan.md` y `tasks.md`.

### 4. Auditar un proyecto existente (`status` / `doctor`)

```bat
:: Ver estado general, IDEs detectados y avance de tareas en cada spec
sdd-init status C:\Proyectos\mi-api

:: Modo auditoría estricta (retorna código 1 si falta algún archivo clave SDD)
sdd-init doctor C:\Proyectos\mi-api
```

### 5. Consultar la ayuda de cualquier comando

```bat
sdd-init --help
sdd-init add-spec --help
sdd-init doctor --help
```

### 6. (Opcional) Agregar `dist\` al `PATH` para usar `sdd-init` desde cualquier carpeta

En CMD (como usuario actual, luego abre una ventana nueva de CMD):

```bat
setx PATH "%PATH%;C:\Users\glrd4\Desktop\EstructuraSDD\dist"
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

Perfiles de stack (`--preset`): `generic` *(por defecto)*, `python`, `node`.

Servidores MCP disponibles (`--mcp`): `filesystem`, `github`, `context7`, `memory`, `sqlite`, `postgres` (o `all` / `none`). Se renderizan automáticamente en el formato nativo de cada IDE (`opencode.json`, `.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json`, `.grok/config.toml`).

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

## CI/CD y Releases multiplataforma (GitHub Actions)

El repositorio incluye dos workflows automáticos:

- **CI (`.github/workflows/ci.yml`):** se ejecuta en cada `push` y `pull_request`, corriendo todas las pruebas y la verificación de instalación en **Windows, Ubuntu y macOS** con Python **3.11, 3.12 y 3.13**.
- **CD / Release (`.github/workflows/release.yml`):** al publicar un tag `v*`, ejecuta las pruebas, compila y prueba los binarios standalone para **Windows (`sdd-init-windows-x64.exe`)**, **Linux (`sdd-init-linux-x64`)** y **macOS (`sdd-init-macos-arm64`)**, genera `SHA256SUMS.txt` y crea automáticamente el **GitHub Release**.
- **Publicación opcional en PyPI (Trusted Publishing OIDC):** incluida en `release.yml` mediante el job `publish-pypi`. Para activarla:
  1. En [PyPI](https://pypi.org/manage/account/publishing/), agrega un *Trusted Publisher* apuntando a `Kniball4726/EstructuraSDD`, workflow `release.yml` y entorno `pypi`.
  2. En tu repo de GitHub (*Settings → Secrets and variables → Actions → Variables*), crea la variable `ENABLE_PYPI` con valor `true`.

Para publicar una nueva versión desde CMD/PowerShell:

```bat
git tag v1.1.0
git push origin v1.1.0
```

---

## Ejecutar pruebas automatizadas

```bat
.venv\Scripts\python.exe -m unittest discover -s tests -v
```
