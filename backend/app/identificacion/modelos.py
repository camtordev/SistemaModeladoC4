"""Elementos C4 identificados (tabla elemento de la Tabla 34)."""

from dataclasses import dataclass, field


@dataclass
class Evidencia:
    """Archivo, línea y dato que justifican un elemento (RF-11)."""

    ruta: str
    linea: int | None = None
    detalle: str = ""

    def texto(self) -> str:
        """Evidencia en una línea: archivo:línea y el dato (RF-11)."""
        lugar = f"{self.ruta}:{self.linea}" if self.linea else self.ruta
        return f"{lugar} {self.detalle}".strip()


@dataclass
class Elemento:
    """Un elemento de los diagramas de Contexto (nivel 1) o Contenedor (nivel 2).

    tipo: sistema, persona, externo o contenedor (Tabla C.1).
    resuelto: el elemento sale de un valor de configuración resuelto con R0;
    los externos que no lo son se marcan como opcionales (R1-11).
    """

    nivel: int
    tipo: str
    nombre: str
    regla: str
    evidencia: list[Evidencia] = field(default_factory=list)
    tecnologia: str | None = None
    variante: str | None = None
    direccion: str = "saliente"
    opcional: bool = False
    resuelto: bool = False
    grupo: bool = False
    reglas: list[str] = field(default_factory=list)
    servicios: list[str] = field(default_factory=list)

    def __post_init__(self):
        """Si no se indican las reglas, el elemento nace de su regla principal."""
        if not self.reglas:
            self.reglas = [self.regla]

    def etiqueta(self) -> str:
        """Nombre con el formato de las tablas del Anexo C, por ejemplo
        "Base de datos (MySQL)" o "Slack (opcional)"."""
        texto = self.nombre
        if self.tecnologia:
            texto += f" ({self.tecnologia})"
        if self.variante:
            texto += f": {self.variante}"
        if self.opcional:
            texto += " (opcional)"
        return texto


@dataclass
class Resultado:
    """Elementos de un análisis y la versión de las reglas que los produjo."""

    version_reglas: str
    elementos: list[Elemento]

    def nivel(self, nivel: int) -> list[Elemento]:
        """Los elementos de un nivel: 1 para Contexto, 2 para Contenedor."""
        return [e for e in self.elementos if e.nivel == nivel]
