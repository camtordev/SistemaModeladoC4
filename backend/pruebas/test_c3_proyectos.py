"""Pruebas del ciclo C3 con los siete proyectos del análisis manual.

Referencia (Snipe-IT, Pterodactyl, Coolify, Koel y UNIT3D): el resultado
esperado es la tabla de elementos del Anexo C con la última versión de las
reglas que se le aplicó, más el cambio que el anexo documenta para Snipe-IT:
league/flysystem-aws-s3-v3 pasa a Amazon Web Services (R1-04, versión 2).

Validación (Event Schedule y Sistema de restaurante): el resultado esperado es
el de la versión 6 que documenta el Anexo C. En el restaurante coincide con la
decisión manual; en Event Schedule quedan los sobrantes y faltantes que el
anexo registra como limitaciones. Los nombres se comparan sin distinguir
mayúsculas, porque el criterio de la Tabla C.1 compara el sistema real y no la
forma de escribir su nombre.
"""

from pathlib import Path

import pytest

from app.identificacion.servicio import identificar
from pruebas.proyectos.ver import hechos_de

E = "entrante"
ESPERADOS = {
    "snipe-it": [
        "grokability/snipe-it",
        "Usuario",
        "superuser",
        ("Aplicación cliente de la API", E),
        "Slack (opcional)",
        ("Proveedor de identidad SCIM (opcional)", E),
        "Microsoft (opcional)",
        "Google (opcional)",
        "Amazon Web Services (opcional)",
        "Proveedor de identidad SAML (opcional)",
        "Rollbar (opcional)",
        "Servidor de correo (smtp)",
        "Oidc (opcional)",
        "SyncAdapters (22) (opcional)",
        "Servidor LDAP (opcional)",
        2,
        "Aplicación web (Laravel, Livewire)",
        "Base de datos (MySQL)",
        "Planificador de tareas",
    ],
    "pterodactyl": [
        "pterodactyl/panel",
        "Usuario",
        "Administrador",
        ("Aplicación cliente de la API", E),
        "Amazon Web Services (opcional)",
        "Mailgun (opcional)",
        "Postmark (opcional)",
        "Servidor de correo (smtp)",
        "pterodactyl (opcional)",
        "google (opcional)",
        "Wings (opcional)",
        "Servidores de bases de datos externos (opcional)",
        2,
        "Aplicación web (Laravel, Blade)",
        "Base de datos (MySQL)",
        "Servidor redis",
        "Worker de colas",
        "Aplicación del lado del cliente (react)",
        "Planificador de tareas",
    ],
    "coolify": [
        "coollabsio/coolify",
        "Usuario",
        ("Aplicación cliente de la API", E),
        ("Clientes MCP (opcional)", E),
        "Amazon Web Services (opcional)",
        "Resend (opcional)",
        "Sentry (opcional)",
        "authentik (opcional)",
        "clerk (opcional)",
        "discord (opcional)",
        "google (opcional)",
        "infomaniak (opcional)",
        "microsoft-azure (opcional)",
        "zitadel (opcional)",
        "Stripe (opcional)",
        "Servidor de correo (opcional)",
        "domain_connect (opcional)",
        "Oidc (opcional)",
        "coollabs (opcional)",
        "pushover (opcional)",
        "telegram (opcional)",
        "coolify (opcional)",
        "hetzner (opcional)",
        "Project (opcional)",
        "Github (opcional)",
        "Gitlab (opcional)",
        "subscription (opcional)",
        "cloudflare (opcional)",
        "digitalocean (opcional)",
        "doppler (opcional)",
        "vultr (opcional)",
        "ServerTransfer (opcional)",
        "docker (opcional)",
        "Slack (opcional)",
        "Webhook (opcional)",
        "Bitbucket (opcional)",
        "Gitea (opcional)",
        "Servidores remotos (SSH) (opcional)",
        2,
        "Aplicación web (Laravel, Livewire)",
        "Base de datos (PostgreSQL)",
        "Servidor redis",
        "Worker de colas",
        "Planificador de tareas",
        "Servidor WebSocket (Reverb)",
    ],
    "restaurante": [
        "SistemaRestauranteCamTorSoft",
        "admin",
        "cocina",
        "cajero",
        "mesero",
        ("Aplicación cliente de la API", E),
        2,
        "Aplicación web (Laravel, Blade)",
        "Base de datos (PostgreSQL)",
    ],
    "koel": [
        "koel/koel",
        "Usuario",
        ("Aplicación cliente de la API", E),
        "Pusher (opcional)",
        "Algolia (opcional)",
        "Spotify (opcional)",
        "Meilisearch (opcional)",
        "Amazon Web Services (opcional)",
        "Laravel Nightwatch (opcional)",
        "Servidor de correo (smtp)",
        "oidc (opcional)",
        "Google (opcional)",
        "gravatar (opcional)",
        "OpenIDConnect (opcional)",
        "github (opcional)",
        "Image (opcional)",
        "Podcast (opcional)",
        "streaming (opcional)",
        "Dropbox (opcional)",
        "Servidor SFTP (opcional)",
        "Servidor WebDAV (opcional)",
        "wikidata (opcional)",
        "ipinfo (opcional)",
        "lemonsqueezy (opcional)",
        "audioscrobbler (opcional)",
        "wikipedia (opcional)",
        "ticketmaster (opcional)",
        "musicbrainz (opcional)",
        "apple (opcional)",
        "Proveedores de IA (opcional)",
        2,
        "Aplicación web (Laravel, Blade)",
        "Base de datos (MySQL)",
        "Aplicación del lado del cliente (vue): resources/assets/js/app.ts",
        "Aplicación del lado del cliente (vue): resources/assets/js/remote/app.ts",
        "Planificador de tareas",
    ],
    "unit3d": [
        "UNIT3D",
        "Usuario",
        "Administrador",
        ("Aplicación cliente de la API", E),
        "IGDB (opcional)",
        "Bots (opcional)",
        "jsdelivr (opcional)",
        "Staff (opcional)",
        "themoviedb (opcional)",
        "announce (opcional)",
        "SystemNotification (opcional)",
        "Servidor de correo (opcional)",
        2,
        "Aplicación web (Laravel, Livewire)",
        "Base de datos (MySQL)",
        "Servidor redis",
        "Worker de colas",
        "Servidor WebSocket (Laravel Echo Server)",
        "Planificador de tareas",
        "Servidor de búsqueda (Meilisearch)",
    ],
    "eventschedule": [
        "eventschedule/eventschedule",
        "Usuario",
        "Administrador",
        ("Aplicación cliente de la API", E),
        "Amazon Web Services (opcional)",
        "Sentry (opcional)",
        "ai (opcional)",
        "map (opcional)",
        "search_console (opcional)",
        "apple (opcional)",
        "Stripe (opcional)",
        "turnstile (opcional)",
        "openai (opcional)",
        "meta (opcional)",
        "facebook (opcional)",
        "twilio (opcional)",
        "Calendars (opcional)",
        "microsoft (opcional)",
        "eventschedule (opcional)",
        "eventbriteapi (opcional)",
        "github (opcional)",
        "ytimg (opcional)",
        "onesignal (opcional)",
        "Outbound (opcional)",
        "Payments (3) (opcional)",
        "digitalocean (opcional)",
        "Updates (opcional)",
        "Venues (opcional)",
        "Google (opcional)",
        "self-update (opcional)",
        "Servidor de correo (opcional)",
        2,
        "Aplicación web (Laravel, Blade)",
        "Base de datos (MySQL)",
        "Aplicación del lado del cliente (vue)",
        "Planificador de tareas",
    ],
}


def esperado(lista):
    nivel, resultado = 1, set()
    for item in lista:
        if item == 2:
            nivel = 2
            continue
        etiqueta, direccion = item if isinstance(item, tuple) else (item, "saliente")
        resultado.add((nivel, etiqueta.lower(), direccion))
    return resultado


def obtenido(nombre):
    return {(e.nivel, e.etiqueta().lower(), e.direccion) for e in identificar(hechos_de(nombre)).elementos}


@pytest.mark.parametrize("nombre", list(ESPERADOS))
def test_proyecto(nombre):
    if not (Path(__file__).parent / "proyectos" / f"{nombre}.json").exists():
        pytest.skip(f"Falta pruebas/proyectos/{nombre}.json: generarlo con pruebas.proyectos.generar")
    esperados, resultado = esperado(ESPERADOS[nombre]), obtenido(nombre)
    assert resultado - esperados == set(), "sobran respecto del Anexo C"
    assert esperados - resultado == set(), "faltan respecto del Anexo C"
