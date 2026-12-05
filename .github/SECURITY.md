# Política de Seguridad

## Versiones soportadas

Las correcciones de seguridad se aplican activamente a las siguientes ramas/versiones:

| Versión | Soportada |
| --- | --- |
| `1.2.x` | Sí |
| `1.1.x` | Solo parches críticos |
| `< 1.1.0` | No |

## Cómo reportar una vulnerabilidad

Por favor **no abras un issue público** para vulnerabilidades de seguridad (por ejemplo, *path traversal* en generación de archivos, inyección en comandos Git o manipulación de plantillas).

Reporta de forma privada mediante:

1. **GitHub Security Advisories** (recomendado): ve a la pestaña **Security → Advisories → Report a vulnerability** en [Kniball4726/EstructuraSDD](https://github.com/Kniball4726/EstructuraSDD/security).
2. Incluye, si es posible:
   - Versión afectada (`sdd-init --version`) y sistema operativo.
   - Pasos mínimos para reproducir el problema.
   - Impacto estimado y sugerencia de mitigación si la conoces.

### Qué puedes esperar

- Confirmación de recepción en un plazo objetivo de **72 horas**.
- Evaluación y plan de corrección coordinado antes de divulgar públicamente el detalle técnico.
- Publicación de un parche en PyPI y GitHub Releases junto con la nota en `CHANGELOG.md`.

## Verificación de integridad de binarios

Cada release en GitHub incluye un archivo `SHA256SUMS.txt` generado en CI para verificar los ejecutables descargados antes de ejecutarlos. Consulta [docs/INSTALL.md](../docs/INSTALL.md) para ver los comandos de verificación por sistema operativo.
