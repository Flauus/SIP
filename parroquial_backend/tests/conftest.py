import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine, Session
from sqlmodel.pool import StaticPool

from app.main import app
from app.core.database import get_session
from app.core.security import hash_password
from app.models.models import Usuario, Feligres, Sacramento, Grupo, CategoriaFinanciera, RolEnum, SacramentoEnum, TipoMovimientoEnum, TipoGrupoEnum
from datetime import date


@pytest.fixture(name="session", scope="function")
def session_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(name="client", scope="function")
def client_fixture(session: Session):
    def get_session_override():
        yield session

    app.dependency_overrides[get_session] = get_session_override
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture(name="admin_user")
def admin_user_fixture(session: Session):
    user = Usuario(
        nombre="Admin", apellidos="Test",
        email="admin@test.mx",
        password_hash=hash_password("admin123"),
        rol=RolEnum.admin,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="admin_token")
def admin_token_fixture(client: TestClient, admin_user: Usuario):
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": "admin@test.mx", "password": "admin123"},
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.fixture(name="auth_headers")
def auth_headers_fixture(admin_token: str):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture(name="feligres_sample")
def feligres_sample_fixture(session: Session):
    f = Feligres(
        nombre="Juan", apellidos="García López",
        fecha_nacimiento=date(1985, 6, 15),
        telefono="9511234567",
        activo=True,
    )
    session.add(f)
    session.commit()
    session.refresh(f)
    return f


@pytest.fixture(name="grupo_sample")
def grupo_sample_fixture(session: Session):
    g = Grupo(
        nombre="Grupo Juvenil Test",
        tipo=TipoGrupoEnum.juvenil,
        activo=True,
    )
    session.add(g)
    session.commit()
    session.refresh(g)
    return g
