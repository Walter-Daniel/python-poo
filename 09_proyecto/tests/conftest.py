"""Fixtures compartidas del proyecto."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from tienda.api.main import crear_app
from tienda.infrastructure import modelos_orm  # noqa: F401
from tienda.infrastructure.db import Base, get_session


@pytest.fixture
def session_factory() -> sessionmaker[Session]:
    """Base SQLite en memoria, aislada por test."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)


@pytest.fixture
def cliente(session_factory: sessionmaker[Session]) -> Iterator[TestClient]:
    """API con la sesión de test inyectada vía dependency_overrides."""
    app = crear_app(inicializar_bd=False)

    def override_get_session() -> Iterator[Session]:
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def producto_teclado(cliente: TestClient) -> dict[str, object]:
    respuesta = cliente.post(
        "/productos",
        json={"nombre": "Teclado", "precio": "49.90", "stock": 5},
    )
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()
