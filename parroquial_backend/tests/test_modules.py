import pytest
from fastapi.testclient import TestClient
from datetime import date


# ─── SACRAMENTOS ──────────────────────────────────────────────────────────────

def test_registrar_sacramento(client: TestClient, auth_headers, feligres_sample):
    resp = client.post(
        "/api/v1/sacramentos/",
        headers=auth_headers,
        json={
            "feligres_id": feligres_sample.id,
            "tipo": "bautismo",
            "fecha": "2000-04-10",
            "lugar": "Parroquia Centro",
            "ministro": "P. José",
            "padrino": "Carlos García",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["tipo"] == "bautismo"
    assert data["feligres_id"] == feligres_sample.id


def test_registrar_sacramento_feligres_inexistente(client: TestClient, auth_headers):
    resp = client.post(
        "/api/v1/sacramentos/",
        headers=auth_headers,
        json={"feligres_id": 9999, "tipo": "bautismo", "fecha": "2000-01-01"},
    )
    assert resp.status_code == 404


def test_listar_sacramentos_por_tipo(client: TestClient, auth_headers, feligres_sample):
    client.post("/api/v1/sacramentos/", headers=auth_headers,
        json={"feligres_id": feligres_sample.id, "tipo": "bautismo", "fecha": "2000-01-01"})
    client.post("/api/v1/sacramentos/", headers=auth_headers,
        json={"feligres_id": feligres_sample.id, "tipo": "confirmacion", "fecha": "2015-05-01"})

    resp = client.get("/api/v1/sacramentos/?tipo=bautismo", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 1


def test_estadisticas_sacramentos(client: TestClient, auth_headers, feligres_sample):
    client.post("/api/v1/sacramentos/", headers=auth_headers,
        json={"feligres_id": feligres_sample.id, "tipo": "bautismo", "fecha": "2000-01-01"})

    resp = client.get("/api/v1/sacramentos/estadisticas/por-tipo", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


# ─── GRUPOS ───────────────────────────────────────────────────────────────────

def test_crear_grupo(client: TestClient, auth_headers):
    resp = client.post(
        "/api/v1/grupos/",
        headers=auth_headers,
        json={
            "nombre": "Grupo de Oración",
            "tipo": "parroquial",
            "lider_nombre": "Ana López",
            "dia_reunion": "Miércoles",
            "hora_reunion": "19:00",
        },
    )
    assert resp.status_code == 201
    assert resp.json()["nombre"] == "Grupo de Oración"


def test_agregar_miembro_grupo(client: TestClient, auth_headers, feligres_sample, grupo_sample):
    resp = client.post(
        f"/api/v1/grupos/{grupo_sample.id}/miembros",
        headers=auth_headers,
        json={"grupo_id": grupo_sample.id, "feligres_id": feligres_sample.id, "rol_en_grupo": "coordinador"},
    )
    assert resp.status_code == 201


def test_agregar_miembro_duplicado(client: TestClient, auth_headers, feligres_sample, grupo_sample):
    client.post(f"/api/v1/grupos/{grupo_sample.id}/miembros", headers=auth_headers,
        json={"grupo_id": grupo_sample.id, "feligres_id": feligres_sample.id})
    # Segunda vez debe fallar
    resp = client.post(f"/api/v1/grupos/{grupo_sample.id}/miembros", headers=auth_headers,
        json={"grupo_id": grupo_sample.id, "feligres_id": feligres_sample.id})
    assert resp.status_code == 400


def test_listar_miembros_grupo(client: TestClient, auth_headers, feligres_sample, grupo_sample):
    client.post(f"/api/v1/grupos/{grupo_sample.id}/miembros", headers=auth_headers,
        json={"grupo_id": grupo_sample.id, "feligres_id": feligres_sample.id})
    resp = client.get(f"/api/v1/grupos/{grupo_sample.id}/miembros", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_crear_sesion_grupo(client: TestClient, auth_headers, grupo_sample):
    resp = client.post(
        f"/api/v1/grupos/{grupo_sample.id}/sesiones",
        headers=auth_headers,
        json={"grupo_id": grupo_sample.id, "fecha": "2025-01-15", "tema": "Bienvenida"},
    )
    assert resp.status_code == 201
    assert resp.json()["tema"] == "Bienvenida"


# ─── ASISTENCIA ───────────────────────────────────────────────────────────────

def test_registrar_asistencia(client: TestClient, auth_headers, feligres_sample, grupo_sample, session):
    from app.models.models import SesionGrupo
    sesion = SesionGrupo(grupo_id=grupo_sample.id, fecha=date(2025, 1, 15))
    session.add(sesion)
    session.commit()
    session.refresh(sesion)

    resp = client.post(
        "/api/v1/asistencia/",
        headers=auth_headers,
        json={"sesion_id": sesion.id, "feligres_id": feligres_sample.id, "presente": True},
    )
    assert resp.status_code == 201
    assert resp.json()["presente"] is True


def test_asistencia_bulk(client: TestClient, auth_headers, feligres_sample, grupo_sample, session):
    from app.models.models import SesionGrupo, Feligres
    sesion = SesionGrupo(grupo_id=grupo_sample.id, fecha=date(2025, 2, 1))
    session.add(sesion)
    f2 = Feligres(nombre="Pedro", apellidos="López", activo=True)
    session.add(f2)
    session.commit()
    session.refresh(sesion)
    session.refresh(f2)

    resp = client.post(
        "/api/v1/asistencia/bulk",
        headers=auth_headers,
        json={
            "sesion_id": sesion.id,
            "registros": [
                {"sesion_id": sesion.id, "feligres_id": feligres_sample.id, "presente": True},
                {"sesion_id": sesion.id, "feligres_id": f2.id, "presente": False},
            ],
        },
    )
    assert resp.status_code == 201
    assert "2 nuevos" in resp.json()["detail"]


# ─── FINANZAS ─────────────────────────────────────────────────────────────────

def test_crear_categoria_financiera(client: TestClient, auth_headers):
    resp = client.post(
        "/api/v1/finanzas/categorias",
        headers=auth_headers,
        json={"nombre": "Diezmos", "tipo": "ingreso"},
    )
    assert resp.status_code == 201
    assert resp.json()["nombre"] == "Diezmos"


def test_crear_movimiento(client: TestClient, auth_headers):
    resp = client.post(
        "/api/v1/finanzas/movimientos",
        headers=auth_headers,
        json={"tipo": "ingreso", "concepto": "Colecta dominical", "monto": 1500.0, "fecha": "2025-05-01"},
    )
    assert resp.status_code == 201
    assert resp.json()["monto"] == 1500.0


def test_monto_negativo_rechazado(client: TestClient, auth_headers):
    resp = client.post(
        "/api/v1/finanzas/movimientos",
        headers=auth_headers,
        json={"tipo": "ingreso", "concepto": "X", "monto": -100.0, "fecha": "2025-05-01"},
    )
    assert resp.status_code == 422


def test_resumen_mes_actual(client: TestClient, auth_headers):
    resp = client.get("/api/v1/finanzas/resumen/mes-actual", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "total_ingresos" in data
    assert "saldo" in data


def test_resumen_anual(client: TestClient, auth_headers):
    resp = client.get("/api/v1/finanzas/resumen/anual?anio=2025", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["meses"]) == 12


# ─── INVENTARIO ───────────────────────────────────────────────────────────────

def test_crear_item_inventario(client: TestClient, auth_headers):
    resp = client.post(
        "/api/v1/inventario/items",
        headers=auth_headers,
        json={"nombre": "Cáliz plateado", "cantidad": 2, "estado": "bueno", "valor_estimado": 1200.0},
    )
    assert resp.status_code == 201
    assert resp.json()["nombre"] == "Cáliz plateado"


def test_dar_baja_item(client: TestClient, auth_headers, session):
    from app.models.models import ItemInventario
    item = ItemInventario(nombre="Item viejo", cantidad=1)
    session.add(item)
    session.commit()
    session.refresh(item)

    resp = client.delete(f"/api/v1/inventario/items/{item.id}", headers=auth_headers)
    assert resp.status_code == 200

    resp2 = client.get(f"/api/v1/inventario/items/{item.id}", headers=auth_headers)
    assert resp2.json()["estado"] == "baja"


def test_estadisticas_inventario(client: TestClient, auth_headers):
    resp = client.get("/api/v1/inventario/estadisticas", headers=auth_headers)
    assert resp.status_code == 200
    assert "total_items" in resp.json()


# ─── ACTAS ────────────────────────────────────────────────────────────────────

def test_crear_acta(client: TestClient, auth_headers):
    resp = client.post(
        "/api/v1/actas/",
        headers=auth_headers,
        json={
            "numero": "ACTA-2025-001",
            "tipo": "reunion",
            "titulo": "Reunión Consejo Pastoral",
            "fecha": "2025-05-10",
            "contenido": "Se discutieron los temas del mes...",
        },
    )
    assert resp.status_code == 201
    assert resp.json()["numero"] == "ACTA-2025-001"


def test_acta_numero_duplicado(client: TestClient, auth_headers):
    payload = {
        "numero": "ACTA-DUP-001",
        "tipo": "reunion",
        "titulo": "Primera acta",
        "fecha": "2025-01-01",
        "contenido": "Contenido",
    }
    client.post("/api/v1/actas/", headers=auth_headers, json=payload)
    resp = client.post("/api/v1/actas/", headers=auth_headers, json=payload)
    assert resp.status_code == 400


def test_firmar_acta(client: TestClient, auth_headers):
    r = client.post("/api/v1/actas/", headers=auth_headers, json={
        "numero": "ACTA-FIRMA-001", "tipo": "reunion", "titulo": "Acta Firma",
        "fecha": "2025-01-01", "contenido": "Contenido"})
    acta_id = r.json()["id"]

    resp = client.post(f"/api/v1/actas/{acta_id}/firmar", headers=auth_headers)
    assert resp.status_code == 200

    # No se puede editar acta firmada
    resp2 = client.patch(f"/api/v1/actas/{acta_id}",
        headers=auth_headers, json={"titulo": "Cambio"})
    assert resp2.status_code == 400


# ─── REPORTES ─────────────────────────────────────────────────────────────────

def test_dashboard_kpi(client: TestClient, auth_headers):
    resp = client.get("/api/v1/reportes/dashboard", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    for key in ["total_feligreses", "total_sacramentos", "total_grupos",
                "total_ingresos_mes", "saldo_mes"]:
        assert key in data


def test_reporte_sacramentos_distribucion(client: TestClient, auth_headers):
    resp = client.get("/api/v1/reportes/sacramentos/distribucion", headers=auth_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_tendencia_financiera(client: TestClient, auth_headers):
    resp = client.get("/api/v1/reportes/finanzas/tendencia-mensual?meses=6", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 6


def test_reporte_catequesis(client: TestClient, auth_headers):
    resp = client.get("/api/v1/reportes/catequesis/avance", headers=auth_headers)
    assert resp.status_code == 200


def test_sync_status(client: TestClient, auth_headers):
    resp = client.get("/api/v1/sync/status", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "pendientes" in data
    assert "sincronizados" in data
