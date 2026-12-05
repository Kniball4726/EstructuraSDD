# Guía de Contribución

¡Gracias por tu interés en contribuir a **sdd-scaffolder (`sdd-init`)**!

Antes de participar, por favor lee y respeta nuestro [Código de Conducta](CODE_OF_CONDUCT.md).

---

## Preparar el entorno de desarrollo

Requiere **Python 3.11+**. El paquete en ejecución no utiliza dependencias externas (solo biblioteca estándar).

```bash
git clone https://github.com/Kniball4726/EstructuraSDD.git
cd EstructuraSDD
python -m venv .venv
```

Activa el entorno virtual:

- **Windows (PowerShell):** `.\.venv\Scripts\Activate.ps1`
- **Windows (CMD):** `.venv\Scripts\activate.bat`
- **Linux / macOS:** `source .venv/bin/activate`

Instala el paquete en modo editable y las herramientas de desarrollo:

```bash
pip install -e .
pip install ruff pyinstaller setuptools
```

---

## Verificaciones obligatorias antes de abrir un Pull Request

1. **Linter (`ruff`):**
   ```bash
   ruff check sdd_scaffolder tests scripts create_sdd.py
   ```
2. **Suite completa de pruebas (`unittest`):**
   ```bash
   python -m unittest discover -s tests -v
   ```
3. **Compilación y smoke test del binario (recomendado si cambias plantillas o CLI):**
   ```bash
   python scripts/build_binary.py
   ```

---

## Principios de arquitectura y código

- **Cero dependencias externas en runtime:** mantén `sdd_scaffolder/` 100% compatible con la biblioteca estándar de Python 3.11+.
- **Compatibilidad con Python 3.11+:** usa `field(default_factory=...)` en dataclasses con valores por defecto no hasheables (como `MappingProxyType`) y evita sintaxis exclusiva de 3.12+.
- **Modularidad estricta (SRP) y grafo acíclico:**
  - Mantén los módulos enfocados y cohesivos (idealmente `< 220` líneas).
  - Separa dominio/catálogos, renderizado puro, servicios de disco y transporte CLI.
  - Evita ciclos de importación entre módulos.
- **Compatibilidad retroactiva:** preserva las exportaciones públicas en `sdd_scaffolder/__init__.py` y `sdd_scaffolder/cli.py`.

---

## Cómo extender el proyecto

### Agregar un nuevo IDE / agente
1. Registra sus metadatos en `sdd_scaffolder/ide_profiles.py` (`IDE_ORDER` y `IDE_PROFILES`).
2. Agrega sus plantillas `.tmpl` en `sdd_scaffolder/template_files/ide/`.
3. Crea su función constructora en `sdd_scaffolder/builders/agent_clis.py` o `editor_suites.py` y regístrala en `sdd_scaffolder/builders/__init__.py`.
4. Añade su detección en `sdd_scaffolder/project_discovery.py` (`_IDE_MARKERS`) y una sugerencia breve en `sdd_scaffolder/cli_presentation.py`.
5. Si soporta MCP de proyecto, agrégalo a `MCP_SUPPORTED_IDES` (`mcp_catalog.py`), `mcp_renderers.py`, `mcp_merger.py` y `mcp_extension.py`.
6. Añade pruebas unitarias en `tests/test_ide_profiles.py` (y `tests/test_extensions.py` si aplica).

### Agregar un nuevo servidor MCP
1. Añade su `McpServerDef` en `sdd_scaffolder/mcp_catalog.py` (`MCP_ORDER` y `MCP_CATALOG`).
2. Añade cobertura en `tests/test_mcp_catalog.py`.

---

## Convención de commits y Pull Requests

- Usa mensajes descriptivos al estilo Conventional Commits (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`).
- Incluye pruebas nuevas para cada bug corregido o funcionalidad añadida.
- Actualiza `CHANGELOG.md` y `README.md` cuando el cambio afecte al CLI o a la experiencia de usuario.
