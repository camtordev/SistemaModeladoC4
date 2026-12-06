"""Tablas de la base de datos (Tabla 34), en el mismo orden que esquema.sql."""

from datetime import datetime

from sqlalchemy import ForeignKey, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base de las tablas de la Tabla 34."""


class Analisis(Base):
    """Un análisis de un proyecto: tabla analisis (RF-19)."""

    __tablename__ = "analisis"
    id: Mapped[int] = mapped_column(primary_key=True)
    nombre_proyecto: Mapped[str]
    fecha: Mapped[datetime] = mapped_column(server_default=text("now()"))
    version_laravel: Mapped[str | None]
    version_php: Mapped[str | None]
    archivos_analizados: Mapped[int]
    version_reglas: Mapped[str]
    advertencias: Mapped[list] = mapped_column(JSONB, default=list)
    no_analizables: Mapped[list] = mapped_column(JSONB, default=list)
    elementos: Mapped[list["ElementoBD"]] = relationship(order_by="ElementoBD.id", cascade="all, delete-orphan")
    diagramas: Mapped[list["Diagrama"]] = relationship(cascade="all, delete-orphan")


class ElementoBD(Base):
    """Un elemento identificado con su regla y evidencia: tabla elemento (RF-11)."""

    __tablename__ = "elemento"
    id: Mapped[int] = mapped_column(primary_key=True)
    analisis_id: Mapped[int] = mapped_column(ForeignKey("analisis.id"))
    nivel: Mapped[int]
    tipo: Mapped[str]
    nombre: Mapped[str]
    tecnologia: Mapped[str | None]
    variante: Mapped[str | None]
    servicios: Mapped[list] = mapped_column(JSONB, default=list)
    opcional: Mapped[bool] = mapped_column(default=False)
    direccion: Mapped[str] = mapped_column(default="saliente")
    regla: Mapped[str]
    evidencia: Mapped[list] = mapped_column(JSONB, default=list)


class Diagrama(Base):
    """Un diagrama, de Contexto o de Contenedor, de un análisis: tabla diagrama."""

    __tablename__ = "diagrama"
    id: Mapped[int] = mapped_column(primary_key=True)
    analisis_id: Mapped[int] = mapped_column(ForeignKey("analisis.id"))
    tipo: Mapped[str]
    versiones: Mapped[list["VersionDiagrama"]] = relationship(
        order_by="VersionDiagrama.numero", cascade="all, delete-orphan"
    )


class VersionDiagrama(Base):
    """Una versión del código y del SVG de un diagrama: tabla version_diagrama (RF-18)."""

    __tablename__ = "version_diagrama"
    id: Mapped[int] = mapped_column(primary_key=True)
    diagrama_id: Mapped[int] = mapped_column(ForeignKey("diagrama.id"))
    numero: Mapped[int]
    codigo: Mapped[str]
    svg: Mapped[str]
    origen: Mapped[str]
    fecha: Mapped[datetime] = mapped_column(server_default=text("now()"))
