"""Errores comunes a los módulos que llaman a otros servicios."""


class ServicioNoDisponible(Exception):
    """Un servicio del sistema (analizador o generador de PlantUML) no respondió
    o respondió con un error que no es del código analizado."""
