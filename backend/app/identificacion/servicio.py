"""Aplicación de las reglas de la versión 6 en el orden del Anexo C (RF-08 a RF-11)."""

from app.identificacion import contenedores as c2
from app.identificacion import correo_notificaciones as correo
from app.identificacion import externos_codigo as codigo
from app.identificacion import externos_paquetes as paquetes
from app.identificacion.ajustes import r1_11_opcionales, r1_12_mismo_proveedor
from app.identificacion.hechos import Hechos
from app.identificacion.modelos import Resultado
from app.identificacion.sistema_personas import r1_01_sistema, r1_02_personas, r1_03_cliente_api


def identificar(hechos: Hechos) -> Resultado:
    """Devuelve los elementos de los niveles 1 y 2 con su regla y evidencia."""
    difusion = c2.r2_06_difusion(hechos)
    busqueda = c2.r2_08_busqueda(hechos)
    # Un servidor de búsqueda que es contenedor (R2-08) no es además sistema externo.
    en_contenedor = {e.tecnologia for e in busqueda}
    externos = [
        *r1_03_cliente_api(hechos),
        *paquetes.r1_04_catalogo(hechos),
        *correo.r1_05_correo(hechos),
        *paquetes.r1_06_services(hechos),
        *codigo.r1_08_grupo_carpeta(hechos, codigo.r1_07_cliente_http(hechos)),
        *correo.r1_09_canales(hechos),
        *codigo.r1_10_ldap(hechos),
        *correo.r1_13_correo_opcional(hechos),
        *codigo.r1_14_webhooks(hechos),
        *codigo.r1_15_ssh(hechos),
        *codigo.r1_17_bd_externas(hechos),
        *paquetes.r1_18_discos(hechos),
        *codigo.r1_19_saloon(hechos),
        *paquetes.r1_20_ia(hechos),
        *[e for e in difusion if e.nivel == 1],
    ]
    externos = [e for e in externos if e.nombre not in en_contenedor]
    externos = r1_12_mismo_proveedor(externos, hechos.reglas["palabras_genericas"])
    r1_11_opcionales(externos)
    nivel2 = [
        c2.r2_01_web(hechos),
        *c2.r2_02_bd(hechos),
        *c2.r2_03_cache_colas(hechos),
        *c2.r2_04_worker(hechos),
        *c2.r2_05_cliente(hechos),
        *[e for e in difusion if e.nivel == 2],
        *c2.r2_07_planificador(hechos),
        *busqueda,
    ]
    elementos = [r1_01_sistema(hechos), *r1_02_personas(hechos), *externos, *nivel2]
    return Resultado(hechos.reglas["version"], elementos)
