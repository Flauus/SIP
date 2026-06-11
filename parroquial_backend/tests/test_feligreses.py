import pytest
from fastapi.testclient import TestClient
from datetime import date


def test_listar_feligreses_vacio(client: TestClient, auth_headers):
    resp = client.get("/api/v1/feligreses/", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["items"] == []


def test_crear_feligres(client: TestClient, auth_headers):
    resp = client.post(
        "/api/v1/feligreses/",
        headers=auth_headers,
        json={
            "nombre": "María",
            "apellidos": "González Ruiz",
            "fecha_nacimiento": "1990-03-20",
            "telefono": "9519876543",
            "colonia": "Jalatlaco",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["nombre"] == "María"
    assert data["apellidos"] == "González Ruiz"
    assert data["activo"] is True
    return data["id"]


def test_obtener_feligres(client: TestClient, auth_headers, feligres_sample):
    resp = client.get(f"/api/v1/feligreses/{feligres_sample.id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["nombre"] == "Juan"


def test_obtener_feligres_no_existe(client: TestClient, auth_headers):
    resp = client.get("/api/v1/feligreses/9999", headers=auth_headers)
    assert resp.status_code == 404


def test_actualizar_feligres(client: TestClient, auth_headers, feligres_sample):
    resp = client.patch(
        f"/api/v1/feligreses/{feligres_sample.id}",
        headers=auth_headers,
        json={"telefono": "9510000001", "colonia": "Centro"},
    )
    assert resp.status_code == 200
    assert resp.json()["telefono"] == "9510000001"


def test_listar_con_busqueda(client: TestClient, auth_headers, feligres_sample):
    resp = client.get("/api/v1/feligreses/?buscar=Juan", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


def test_listar_busqueda_sin_resultados(client: TestClient, auth_headers, feligres_sample):
    resp = client.get("/api/v1/feligreses/?buscar=ZZZ_noexiste", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 0


def test_listar_paginacion(client: TestClient, auth_headers, session):
    from app.models.models import Feligres
    for i in range(15):
        f = Feligres(nombre=f"Test{i}", apellidos="Apellido", activo=True)
        session.add(f)
    session.commit()

    resp = client.get("/api/v1/feligreses/?page=1&size=5", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) == 5
    assert data["pages"] == 3


def test_eliminar_feligres_soft_delete(client: TestClient, auth_headers, feligres_sample):
    resp = client.delete(f"/api/v1/feligreses/{feligres_sample.id}", headers=auth_headers)
    assert resp.status_code == 200

    # Verificar que queda inactivo
    resp2 = client.get(f"/api/v1/feligreses/{feligres_sample.id}", headers=auth_headers)
    assert resp2.json()["activo"] is False


def test_sacramentos_de_feligres_vacio(client: TestClient, auth_headers, feligres_sample):
    resp = client.get(f"/api/v1/feligreses/{feligres_sample.id}/sacramentos", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json() == []


def test_grupos_de_feligres_vacio(client: TestClient, auth_headers, feligres_sample):
    resp = client.get(f"/api/v1/feligreses/{feligres_sample.id}/grupos", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json() == []


def test_crear_feligres_sin_auth(client: TestClient):
    resp = client.post("/api/v1/feligreses/", json={"nombre": "X", "apellidos": "Y"})
    assert resp.status_code == 401
