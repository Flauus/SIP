"""
Pruebas de integración — Sistema Parroquial v5.0
Ejecutar: pytest tests/ -v
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine, SQLModel
from sqlmodel.pool import StaticPool

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture(name="session", scope="session")
def session_fixture():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    from app.core.security import hash_password
    from app.models.usuario import Usuario
    with Session(engine) as session:
        admin = Usuario(
            nombre="Test Admin", email="test@test.com",
            rol="admin", hashed_password=hash_password("Test1234!")
        )
        session.add(admin)
        session.commit()
    yield engine


@pytest.fixture(name="client")
def client_fixture(session):
    from app.main import app
    from app.core.database import get_session
    from sqlmodel import Session

    def override_session():
        with Session(session) as s:
            yield s

    app.dependency_overrides[get_session] = override_session
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture(name="token")
def token_fixture(client):
    r = client.post("/api/v1/auth/login", data={"username": "test@test.com", "password": "Test1234!"})
    assert r.status_code == 200
    return r.json()["access_token"]


# ─── Health ───────────────────────────────────────────────────────────────────

def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


def test_root(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "app" in r.json()


# ─── Auth ─────────────────────────────────────────────────────────────────────

def test_login_ok(client):
    r = client.post("/api/v1/auth/login", data={"username": "test@test.com", "password": "Test1234!"})
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    r = client.post("/api/v1/auth/login", data={"username": "test@test.com", "password": "wrong"})
    assert r.status_code == 401


def test_me(client, token):
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == "test@test.com"


def test_sin_token_401(client):
    r = client.get("/api/v1/feligreses")
    assert r.status_code == 401


# ─── Feligreses ───────────────────────────────────────────────────────────────

def test_crear_feligres(client, token):
    r = client.post(
        "/api/v1/feligreses",
        json={"nombre": "Juan", "apellido": "García", "sexo": "M"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 201
    data = r.json()
    assert data["nombre"] == "Juan"
    assert data["codigo"].startswith("FEL-")
    return data["id"]


def test_listar_feligreses(client, token):
    r = client.get("/api/v1/feligreses", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_count_feligreses(client, token):
    r = client.get("/api/v1/feligreses/count", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert "total" in r.json()


def test_buscar_feligres(client, token):
    r = client.get("/api/v1/feligreses?q=Juan", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200


# ─── Sacramentos ──────────────────────────────────────────────────────────────

def test_crear_sacramento(client, token):
    # Primero crear feligrés
    fid = client.post(
        "/api/v1/feligreses",
        json={"nombre": "Maria", "apellido": "Lopez"},
        headers={"Authorization": f"Bearer {token}"},
    ).json()["id"]

    r = client.post(
        "/api/v1/sacramentos",
        json={"feligres_id": fid, "tipo": "bautismo", "fecha": "2020-01-15"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 201
    assert r.json()["tipo"] == "bautismo"


def test_stats_sacramentos(client, token):
    r = client.get("/api/v1/sacramentos/stats/resumen", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200


# ─── Grupos ──────────────────────────────────────────────────────────────────

def test_crud_grupo(client, token):
    headers = {"Authorization": f"Bearer {token}"}
    # Crear
    r = client.post("/api/v1/grupos", json={"nombre": "Coro Parroquial", "tipo": "coro"}, headers=headers)
    assert r.status_code == 201
    gid = r.json()["id"]

    # Leer
    r = client.get(f"/api/v1/grupos/{gid}", headers=headers)
    assert r.status_code == 200

    # Actualizar
    r = client.put(f"/api/v1/grupos/{gid}", json={"descripcion": "Coro principal"}, headers=headers)
    assert r.status_code == 200

    # Listar
    r = client.get("/api/v1/grupos", headers=headers)
    assert r.status_code == 200


# ─── Finanzas ─────────────────────────────────────────────────────────────────

def test_crear_transaccion(client, token):
    headers = {"Authorization": f"Bearer {token}"}
    r = client.post(
        "/api/v1/finanzas/transacciones",
        json={"tipo": "ingreso", "categoria": "diezmo", "monto": 500.0, "fecha": "2025-01-01", "descripcion": "Diezmo enero"},
        headers=headers,
    )
    assert r.status_code == 201
    assert r.json()["monto"] == 500.0


def test_balance(client, token):
    r = client.get("/api/v1/finanzas/balance", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert "ingresos" in r.json()


# ─── Inventario ──────────────────────────────────────────────────────────────

def test_crud_bien(client, token):
    headers = {"Authorization": f"Bearer {token}"}
    r = client.post(
        "/api/v1/inventario",
        json={"nombre": "Cáliz de plata", "categoria": "liturgico", "estado": "bueno"},
        headers=headers,
    )
    assert r.status_code == 201
    bid = r.json()["id"]

    r = client.get(f"/api/v1/inventario/{bid}", headers=headers)
    assert r.status_code == 200
    assert r.json()["nombre"] == "Cáliz de plata"


# ─── Actas ────────────────────────────────────────────────────────────────────

def test_crud_acta(client, token):
    headers = {"Authorization": f"Bearer {token}"}
    r = client.post(
        "/api/v1/actas",
        json={"titulo": "Reunión de pastoral", "tipo": "reunion", "fecha": "2025-01-10", "contenido": "Se discutieron los temas del mes."},
        headers=headers,
    )
    assert r.status_code == 201
    aid = r.json()["id"]

    r = client.post(f"/api/v1/actas/{aid}/firmar", headers=headers)
    assert r.status_code == 200
    assert r.json()["estado"] == "firmada"


# ─── Reportes ────────────────────────────────────────────────────────────────

def test_dashboard_kpis(client, token):
    r = client.get("/api/v1/reportes/dashboard", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    data = r.json()
    assert "feligreses" in data
    assert "finanzas_mes" in data


def test_reporte_feligreses(client, token):
    r = client.get("/api/v1/reportes/feligreses", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200


def test_reporte_finanzas(client, token):
    r = client.get("/api/v1/reportes/finanzas", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert "meses" in r.json()


def test_reporte_sacramentos(client, token):
    r = client.get("/api/v1/reportes/sacramentos", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200


def test_sync_status(client, token):
    r = client.get("/api/v1/sync/status", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert "estado" in r.json()
