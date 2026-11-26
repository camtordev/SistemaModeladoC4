"""Arranque de la aplicación."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import analisis, historial
from app.config import Configuracion
from app.errores import ServicioNoDisponible
from app.historial.conexion import crear_motor


def crear_app(config: Configuracion | None = None) -> FastAPI:
    """Crea la aplicación y registra los servicios web."""
    app = FastAPI(title="Modelador C4")
    app.state.config = config or Configuracion()
    app.state.motor = crear_motor(app.state.config.url_base_datos)
    app.include_router(analisis.router)
    app.include_router(historial.router)

    @app.exception_handler(ServicioNoDisponible)
    async def servicio_no_disponible(_: Request, error: ServicioNoDisponible) -> JSONResponse:
        """Un servicio interno falló: no es un error del proyecto cargado ni del código editado."""
        return JSONResponse(status_code=502, content={"detail": str(error)})

    return app
