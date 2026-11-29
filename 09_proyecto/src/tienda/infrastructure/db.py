"""Configuración de SQLAlchemy y sesión de base de datos."""

import os
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

URL_BASE_DATOS = os.getenv("TIENDA_DB_URL", "sqlite:///./tienda.db")


class Base(DeclarativeBase):
    pass


connect_args = {"check_same_thread": False} if URL_BASE_DATOS.startswith("sqlite") else {}
engine = create_engine(URL_BASE_DATOS, connect_args=connect_args)

SessionLocal = sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)


def crear_tablas() -> None:
    """Crea las tablas si no existen. Importa los modelos para registrarlos."""
    from tienda.infrastructure import modelos_orm  # noqa: F401

    Base.metadata.create_all(engine)


def get_session() -> Iterator[Session]:
    """Dependencia de FastAPI: una sesión por request."""
    with SessionLocal() as session:
        yield session
