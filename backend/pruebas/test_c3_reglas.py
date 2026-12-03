"""Pruebas unitarias de las reglas, con entradas mínimas tomadas de los
fragmentos del Anexo C."""

from app.config import RUTA_REGLAS
from app.identificacion.ajustes import r1_12_mismo_proveedor
from app.identificacion.configuracion import r0_valor
from app.identificacion.contenedores import r2_04_worker, r2_05_cliente, r2_06_difusion, r2_08_busqueda
from app.identificacion.externos_codigo import nombre_por_dominio
from app.identificacion.hechos import Hechos, cargar_reglas
from app.identificacion.modelos import Elemento
from app.identificacion.sistema_personas import r1_01_sistema, r1_02_personas, r1_03_cliente_api

REGLAS = cargar_reglas(RUTA_REGLAS)


def hechos(archivos=(), composer=None, entorno=None, **kw):
    return Hechos("mi-carpeta", composer or {"name": "acme/app"}, entorno or {}, list(archivos), REGLAS, **kw)


def archivo(ruta, **datos):
    base = {
        "ruta": ruta,
        "clases": [],
        "nombres": [],
        "llamadas": [],
        "cadenas": [],
        "rutas": [],
        "config": [],
        "env": [],
        "arreglo": None,
    }
    return base | datos


def grupo(middleware, prefijo=None, archivo_rutas=None, linea=1):
    return {
        "tipo": "grupo",
        "middleware": middleware,
        "heredado": [],
        "prefijo": prefijo,
        "archivo": archivo_rutas,
        "linea": linea,
    }


def test_r0_orden_env_ejemplo_y_defecto():
    h = hechos(
        [archivo("config/database.php", env=[{"clave": "DB_CONNECTION", "defecto": "sqlite", "linea": 3}])],
        entorno={"MAIL_MAILER": {"valor": "smtp", "origen": ".env"}},
    )
    assert r0_valor(h, "MAIL_MAILER")[0] == "smtp"
    assert r0_valor(h, "DB_CONNECTION")[0] == "sqlite"
    assert r0_valor(h, "QUEUE_CONNECTION") == (None, None)


def test_r1_01_laravel_laravel_usa_app_name_y_luego_carpeta():
    """Restaurante: el name es laravel/laravel y APP_NAME está en .env (Tabla C.11)."""
    con_nombre = hechos(
        composer={"name": "laravel/laravel"},
        entorno={"APP_NAME": {"valor": "SistemaRestauranteCamTorSoft", "origen": ".env"}},
    )
    assert r1_01_sistema(con_nombre).nombre == "SistemaRestauranteCamTorSoft"
    sin_nombre = hechos(
        composer={"name": "laravel/laravel"}, entorno={"APP_NAME": {"valor": "Laravel", "origen": ".env"}}
    )
    assert r1_01_sistema(sin_nombre).nombre == "mi-carpeta"


def test_r1_02_roles_reemplazan_a_usuario():
    """Restaurante: role:admin, role:cocina, role:cajero y role:mesero (Fragmento de la sección 5)."""
    rutas = [grupo(["web"])] + [grupo([f"role:{r}"]) for r in ("admin", "cocina", "cajero", "mesero")]
    nombres = {p.nombre for p in r1_02_personas(hechos([archivo("routes/web.php", rutas=rutas)]))}
    assert nombres == {"admin", "cocina", "cajero", "mesero"}


def test_r1_02_administrador_por_middleware_admin():
    """Versión 2, Pterodactyl: un middleware cuyo nombre o parámetro contiene admin."""

    def personas(middleware):
        return {p.nombre for p in r1_02_personas(hechos([archivo("r.php", rutas=[grupo(["web", middleware])])]))}

    assert personas("Pterodactyl\\Http\\Middleware\\AdminAuthenticate") == {"Usuario", "Administrador"}
    assert personas("can:admin") == {"Usuario", "Administrador"}
    assert personas("authorize:superuser") == {"Usuario", "superuser"}
    assert personas("auth") == {"Usuario"}


def test_r1_03_grupo_de_api():
    """Snipe-IT: archivo registrado como api: en bootstrap/app.php."""
    registro = {"tipo": "registro", "grupo": "api", "archivo": "routes/api.php", "linea": 9}
    h = hechos([archivo("bootstrap/app.php", rutas=[registro])])
    assert r1_03_cliente_api(h)[0].direccion == "entrante"
    assert r1_03_cliente_api(hechos([archivo("routes/web.php", rutas=[grupo(["web"])])])) == []


def test_r1_07_nombre_por_dominio():
    assert nombre_por_dominio("https://api.hetzner.cloud/v1") == "hetzner"
    assert nombre_por_dominio("https://ws.audioscrobbler.com/2.0") == "audioscrobbler"
    assert nombre_por_dominio("http://localhost") is None
    assert nombre_por_dominio("https://{$host}/api") is None


def test_r1_12_mismo_proveedor():
    """Snipe-IT: Microsoft Graph y Microsoft Teams; Koel: dropbox y dropboxapi."""
    externos = [
        Elemento(1, "externo", n, "R1-04")
        for n in ("Microsoft Graph", "Microsoft Teams", "Dropbox", "dropboxapi", "Servidor LDAP", "Servidor de correo")
    ]
    nombres = {e.nombre for e in r1_12_mismo_proveedor(externos, REGLAS["palabras_genericas"])}
    assert nombres == {"Microsoft", "Dropbox", "Servidor LDAP", "Servidor de correo"}


def test_r2_04_worker_requiere_should_queue():
    """Restaurante: la cola por defecto de Laravel 12 es database y no hay clases ShouldQueue."""
    entorno = {"QUEUE_CONNECTION": {"valor": "database", "origen": ".env"}}
    assert r2_04_worker(hechos(entorno=entorno)) == []
    clase = {
        "nombre": "App\\Jobs\\X",
        "tipo": "clase",
        "hereda": None,
        "metodos": [],
        "linea": 5,
        "implementa": ["Illuminate\\Contracts\\Queue\\ShouldQueue"],
    }
    assert (
        r2_04_worker(hechos([archivo("app/Jobs/X.php", clases=[clase])], entorno=entorno))[0].nombre
        == "Worker de colas"
    )


def test_r2_05_una_aplicacion_por_entrada_de_vite():
    vite = (
        "laravel({ input: ['resources/assets/sass/app.scss', 'resources/assets/js/app.ts', "
        "'resources/assets/js/remote/app.ts'] })"
    )
    elementos = r2_05_cliente(hechos(package={"dependencies": {"vue": "^3"}}, vite=vite))
    assert [e.variante for e in elementos] == ["resources/assets/js/app.ts", "resources/assets/js/remote/app.ts"]


def test_v6_middleware_por_caso_de_enumeracion():
    """UNIT3D: Route::middleware(MiddlewareGroup::WEB->value)."""
    enum = {
        "nombre": "App\\Enums\\MiddlewareGroup",
        "tipo": "enumeracion",
        "hereda": None,
        "implementa": [],
        "metodos": [],
        "casos": {"WEB": "web"},
        "linea": 19,
    }
    rutas = [grupo(["App\\Enums\\MiddlewareGroup::WEB->value"], archivo_rutas="routes/web.php")]
    h = hechos([archivo("app/Enums/MiddlewareGroup.php", clases=[enum]), archivo("app/Providers/R.php", rutas=rutas)])
    assert {p.nombre for p in r1_02_personas(h)} == {"Usuario"}


def test_v6_r2_05_solo_entradas_app_o_main():
    """Event Schedule: 23 entradas de Vite, de las que solo app.js es una aplicación."""
    vite = "input: ['resources/js/app.js', 'resources/js/guest.js', 'resources/js/pages/graphic.js']"
    elementos = r2_05_cliente(hechos(package={"dependencies": {"vue": "^3"}}, vite=vite))
    assert len(elementos) == 1 and elementos[0].variante is None


def test_v6_servidor_websocket_y_busqueda():
    """UNIT3D: difusión redis con laravel-echo-server, y Scout con Meilisearch."""
    entorno = {
        "BROADCAST_CONNECTION": {"valor": "redis", "origen": ".env.example"},
        "SCOUT_DRIVER": {"valor": "meilisearch", "origen": ".env.example"},
    }
    h = hechos(entorno=entorno, package={"dependencies": {"laravel-echo-server": "^1.6"}})
    assert r2_06_difusion(h)[0].etiqueta() == "Servidor WebSocket (Laravel Echo Server)"
    assert r2_08_busqueda(h)[0].etiqueta() == "Servidor de búsqueda (Meilisearch)"
