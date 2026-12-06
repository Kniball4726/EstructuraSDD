"""Perfiles ortogonales de tipo de desarrollo/arquitectura (`--type`)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from .suggestions import format_suggestion


@dataclass(frozen=True)
class AppTypeProfile:
    """Guías arquitectónicas y de verificación SDD según el tipo de software."""

    key: str
    display_name: str
    description: str
    architecture_focus: str
    nfr_focus: str
    plan_layers: str
    verification_focus: str


DEFAULT_APP_TYPE: str = "general"

APP_TYPE_ORDER: tuple[str, ...] = (
    "general",
    "api",
    "web",
    "microservice",
    "desktop",
    "cli",
)

APP_TYPES: Mapping[str, AppTypeProfile] = MappingProxyType(
    {
        "general": AppTypeProfile(
            key="general",
            display_name="General",
            description="Proyecto de propósito general (estructura SDD abierta)",
            architecture_focus="Diseño modular desacoplado con límites claros entre dominio e infraestructura.",
            nfr_focus="Rendimiento, seguridad, mantenibilidad o usabilidad.",
            plan_layers="dominio, servicios/casos de uso e infraestructura/adaptadores.",
            verification_focus="pruebas unitarias y de integración",
        ),
        "api": AppTypeProfile(
            key="api",
            display_name="API (REST / GraphQL / RPC)",
            description="Servicio de endpoints, contratos de datos y autenticación",
            architecture_focus="Contratos explícitos de entrada/salida, validación estricta en frontera, códigos de error homogéneos y lógica de negocio aislada del transporte HTTP/RPC.",
            nfr_focus="Latencia p95, autenticación/autorización, validación de esquemas, rate-limiting y trazabilidad de errores.",
            plan_layers="routes/controllers -> schemas/DTOs -> services/use-cases -> domain -> repositories.",
            verification_focus="pruebas de contrato de endpoints, validación y casos de error",
        ),
        "web": AppTypeProfile(
            key="web",
            display_name="Aplicación Web",
            description="Frontend SPA/SSR o aplicación web full-stack",
            architecture_focus="Separación estricta entre estado/lógica de dominio, acceso a datos y componentes de presentación reutilizables.",
            nfr_focus="Accesibilidad (WCAG), diseño responsive, rendimiento de carga (Core Web Vitals) y seguridad frente a XSS/CSRF.",
            plan_layers="pages/routes -> components (UI pura) -> hooks/state -> services/api -> domain.",
            verification_focus="pruebas de componentes, estado y flujos críticos E2E",
        ),
        "microservice": AppTypeProfile(
            key="microservice",
            display_name="Microservicio",
            description="Servicio distribuido con límites de dominio y observabilidad",
            architecture_focus="Bounded context autónomo, operaciones idempotentes, configuración por variables de entorno, healthchecks (`/health`, `/ready`) y telemetría estructurada.",
            nfr_focus="Resiliencia (timeouts, retries, circuit breaker), observabilidad (logs JSON, métricas, trazas), escalabilidad horizontal y despliegue en contenedor.",
            plan_layers="entrypoints (HTTP/events) -> application/handlers -> domain -> adapters (DB, broker, clients).",
            verification_focus="pruebas de contratos, idempotencia, fallos transitorios y healthchecks",
        ),
        "desktop": AppTypeProfile(
            key="desktop",
            display_name="Aplicación de Escritorio",
            description="Software nativo o multiplataforma con interfaz local",
            architecture_focus="Desacoplar la capa de interfaz/ventanas de los servicios de negocio y persistencia local; operaciones largas siempre fuera del hilo principal de UI.",
            nfr_focus="Fluidez de interfaz (sin bloqueos), soporte offline-first, almacenamiento local seguro y empaquetado/instalador multiplataforma.",
            plan_layers="ui/views -> viewmodels/controllers -> services -> domain -> local-storage/platform.",
            verification_focus="pruebas de lógica de aplicación, persistencia local y empaquetado",
        ),
        "cli": AppTypeProfile(
            key="cli",
            display_name="CLI / Librería",
            description="Herramienta de línea de comandos o paquete reutilizable",
            architecture_focus="Separar completamente el parseo de argumentos y salida de consola de los servicios puros reutilizables; respetar TTY, `NO_COLOR` y códigos de salida POSIX.",
            nfr_focus="Tiempos de arranque rápidos, mensajes de error accionables, soporte pipe/JSON, compatibilidad multiplataforma y versionado semántico.",
            plan_layers="cli (parsers/router/presentación) -> services -> domain -> io/adapters.",
            verification_focus="pruebas de comandos CLI, códigos de salida y contratos de API pública",
        ),
    }
)


def get_app_type(name: str) -> AppTypeProfile:
    """Obtiene un perfil de tipo de aplicación válido (insensible a mayúsculas)."""
    key = name.strip().lower()
    if key not in APP_TYPES:
        available = ", ".join(APP_TYPE_ORDER)
        suggestion = format_suggestion(key, APP_TYPE_ORDER)
        raise ValueError(
            f"Tipo de desarrollo '{name}' no reconocido.{suggestion} Opciones válidas: {available}."
        )
    return APP_TYPES[key]


def parse_app_type_selection(raw: str) -> str:
    """Convierte selección interactiva (`''`, `'1'`, `'api'`) en una clave válida."""
    cleaned = raw.strip().lower()
    if not cleaned:
        return DEFAULT_APP_TYPE
    if cleaned.isdigit():
        index = int(cleaned) - 1
        if not (0 <= index < len(APP_TYPE_ORDER)):
            raise ValueError(
                f"Opción de tipo '{cleaned}' fuera de rango. Elige entre 1 y {len(APP_TYPE_ORDER)}."
            )
        return APP_TYPE_ORDER[index]
    return get_app_type(cleaned).key
