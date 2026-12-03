"""Datos que pueden usar las reglas (Anexo C, Tabla C.2).

Reúne en un solo objeto lo que entrega la carga (C1), lo que devuelve el
analizador (C2) y los archivos que se leen como texto: package.json, la
configuración de Vite y las vistas Blade (4.4.3).
"""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_EN_BLADE = re.compile(r"""config\(\s*['"](services\.[^'"]+)['"]""")


@dataclass
class Hechos:
    """Entrada de las reglas. archivos: datos del analizador por archivo PHP."""

    nombre_carpeta: str
    composer: dict
    entorno: dict
    archivos: list[dict]
    reglas: dict
    package: dict = field(default_factory=dict)
    vite: str = ""
    blade_config: list[dict] = field(default_factory=list)

    def paquetes(self) -> dict:
        """Paquetes de la sección require de composer.json (Tabla C.2)."""
        return self.composer.get("require", {}) if isinstance(self.composer, dict) else {}

    def config(self, nombre: str) -> dict:
        """Arreglo que devuelve config/<nombre>.php, o {} si no existe."""
        for archivo in self.archivos:
            if archivo["ruta"] == f"config/{nombre}.php":
                return archivo.get("arreglo") or {}
        return {}

    def valor_enum(self, referencia: str) -> str | None:
        """Valor de "Clase::CASO->value" si la enumeración está en el proyecto (R1-02, versión 5)."""
        clase, _, caso = referencia.removesuffix("->value").rpartition("::")
        for archivo in self.archivos:
            for c in archivo.get("clases", []):
                if c["nombre"] == clase and caso in c.get("casos", {}):
                    return c["casos"][caso]
        return None

    def clases(self):
        """Archivos que declaran una clase (no una interfaz ni un trait), con esa clase."""
        for archivo in self.archivos:
            clase = next((c for c in archivo.get("clases", []) if c["tipo"] == "clase"), None)
            if clase:
                yield archivo, clase


def cargar_reglas(ruta: Path) -> dict:
    """Lee el archivo de reglas (RNF-11, Tabla 32)."""
    return json.loads(ruta.read_text(encoding="utf-8"))


def leer_textos(carpeta: Path, rutas: list[str]) -> dict:
    """Lee package.json, vite.config.* y busca config('services...') en las
    vistas Blade, que no son PHP y no pasan por el analizador (R1-06, R2-05)."""
    textos = {"package": {}, "vite": "", "blade_config": []}
    for ruta in rutas:
        contenido = (carpeta / ruta).read_text(encoding="utf-8", errors="replace")
        if ruta == "package.json":
            try:
                textos["package"] = json.loads(contenido)
            except ValueError:
                textos["package"] = {}
        elif ruta.startswith("vite.config."):
            textos["vite"] = contenido
        elif ruta.endswith(".blade.php"):
            for numero, linea in enumerate(contenido.splitlines(), 1):
                for clave in CONFIG_EN_BLADE.findall(linea):
                    textos["blade_config"].append({"clave": clave, "ruta": ruta, "linea": numero})
    return textos


def construir_hechos(proyecto, analisis: dict, textos: dict, reglas: dict) -> Hechos:
    """Une la carga, el análisis del código y los textos en un objeto Hechos."""
    return Hechos(
        nombre_carpeta=proyecto.nombre_carpeta,
        composer=proyecto.composer,
        entorno=proyecto.entorno,
        archivos=analisis.get("archivos", []),
        reglas=reglas,
        package=textos.get("package", {}),
        vite=textos.get("vite", ""),
        blade_config=textos.get("blade_config", []),
    )
