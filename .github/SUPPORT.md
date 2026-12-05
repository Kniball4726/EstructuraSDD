# Soporte y Ayuda

¿Tienes dudas al usar **sdd-scaffolder (`sdd-init`)** o necesitas ayuda con una configuración multi-IDE / MCP?

## Antes de abrir una consulta

1. Revisa la documentación principal en [README.md](../README.md) y la guía detallada de instalación en [docs/INSTALL.md](../docs/INSTALL.md).
2. Comprueba tu instalación y el estado de tu proyecto SDD:
   ```bash
   sdd-init --version
   sdd-init list
   sdd-init doctor .
   ```

## Dónde pedir ayuda

- **Reportes de bugs o errores reproducibles:** abre un issue en [GitHub Issues](https://github.com/Kniball4726/EstructuraSDD/issues) incluyendo:
  - Sistema operativo y versión de Python (`python --version`) o si usas el binario standalone.
  - Versión del CLI (`sdd-init --version`).
  - Comando exacto ejecutado y mensaje de error completo.
  - Salida de `sdd-init doctor <ruta> --json` si el problema ocurre en un proyecto existente.
- **Ideas de nuevos IDEs, presets o servidores MCP:** abre un issue de propuesta revisando antes [docs/ROADMAP.md](../docs/ROADMAP.md).
- **Vulnerabilidades de seguridad:** sigue las instrucciones privadas en [SECURITY.md](SECURITY.md).

## Preguntas frecuentes rápidas

- **El comando `sdd-init` no se reconoce tras `pip install`:** verifica que la carpeta `Scripts/` (Windows) o `~/.local/bin` (Linux/macOS) esté en tu `PATH`, o usa `pipx install sdd-scaffolder`.
- **La consola muestra caracteres raros en Windows CMD clásico:** ejecuta `chcp 65001` o usa Windows Terminal / PowerShell; el banner y el árbol degradan automáticamente a ASCII si la terminal no soporta UTF-8.
- **Quiero desactivar colores o el banner en scripts CI:** usa `--no-color`, `--no-banner` o define `NO_COLOR=1`.
