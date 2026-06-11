import pytest
from fastapi.testclient import TestClient


def test_emitir_constancia(client: TestClient, auth_headers, feligres_sample):
    resp = client.post(
        "/api/v1/constancias/",
        headers=auth_headers,
        json={"feligres_id": feligres_sample.id, "tipo": "bautismo"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["feligres_id"] == feligres_sample.id
    assert data["vigente"] is True
    assert data["folio"].startswith("C")
    assert data["qr_code"] is not None
    return data


def test_verificar_constancia_valida(client: TestClient, auth_headers, feligres_sample):
    # Crear constancia
    r = client.post("/api/v1/constancias/", headers=auth_headers,
        json={"feligres_id": feligres_sample.id, "tipo": "bautismo"})
    folio = r.json()["folio"]

    # Verificar (endpoint público)
    resp = client.get(f"/api/v1/constancias/verificar/{folio}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["valida"] is True
    assert data["folio"] == folio


def test_verificar_constancia_inexistente(client: TestClient):
    resp = client.get("/api/v1/constancias/verificar/FOLIO-FALSO-999")
    assert resp.status_code == 200
    assert resp.json()["valida"] is False


def test_descargar_pdf_constancia(client: TestClient, auth_headers, feligres_sample):
    r = client.post("/api/v1/constancias/", headers=auth_headers,
        json={"feligres_id": feligres_sample.id, "tipo": "bautismo"})
    constancia_id = r.json()["id"]

    resp = client.get(f"/api/v1/constancias/{constancia_id}/pdf", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert len(resp.content) > 1000  # PDF tiene contenido


def test_invalidar_constancia(client: TestClient, auth_headers, feligres_sample):
    r = client.post("/api/v1/constancias/", headers=auth_headers,
        json={"feligres_id": feligres_sample.id, "tipo": "bautismo"})
    constancia_id = r.json()["id"]
    folio = r.json()["folio"]

    # Invalidar
    resp = client.delete(f"/api/v1/constancias/{constancia_id}/invalidar", headers=auth_headers)
    assert resp.status_code == 200

    # Verificar que ya no es válida
    resp2 = client.get(f"/api/v1/constancias/verificar/{folio}")
    assert resp2.json()["valida"] is False


def test_constancias_por_feligres(client: TestClient, auth_headers, feligres_sample):
    client.post("/api/v1/constancias/", headers=auth_headers,
        json={"feligres_id": feligres_sample.id, "tipo": "bautismo"})
    client.post("/api/v1/constancias/", headers=auth_headers,
        json={"feligres_id": feligres_sample.id, "tipo": "primera_comunion"})

    resp = client.get(f"/api/v1/constancias/feligres/{feligres_sample.id}", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_pdf_constancia_invalida_rechazada(client: TestClient, auth_headers, feligres_sample):
    r = client.post("/api/v1/constancias/", headers=auth_headers,
        json={"feligres_id": feligres_sample.id, "tipo": "bautismo"})
    constancia_id = r.json()["id"]

    client.delete(f"/api/v1/constancias/{constancia_id}/invalidar", headers=auth_headers)

    resp = client.get(f"/api/v1/constancias/{constancia_id}/pdf", headers=auth_headers)
    assert resp.status_code == 400


def test_constancia_feligres_inexistente(client: TestClient, auth_headers):
    resp = client.post("/api/v1/constancias/", headers=auth_headers,
        json={"feligres_id": 99999, "tipo": "bautismo"})
    assert resp.status_code == 404
