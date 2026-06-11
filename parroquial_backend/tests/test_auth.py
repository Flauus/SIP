import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session


def test_health(client: TestClient):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_root(client: TestClient):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "version" in resp.json()


def test_login_ok(client: TestClient, admin_user):
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": "admin@test.mx", "password": "admin123"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["rol"] == "admin"


def test_login_wrong_password(client: TestClient, admin_user):
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": "admin@test.mx", "password": "wrong"},
    )
    assert resp.status_code == 401


def test_login_unknown_user(client: TestClient):
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": "noexiste@test.mx", "password": "xxx"},
    )
    assert resp.status_code == 401


def test_me_authenticated(client: TestClient, auth_headers, admin_user):
    resp = client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "admin@test.mx"


def test_me_unauthenticated(client: TestClient):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_register_new_user(client: TestClient, auth_headers):
    resp = client.post(
        "/api/v1/auth/register",
        headers=auth_headers,
        json={
            "nombre": "Nuevo",
            "apellidos": "Usuario",
            "email": "nuevo@test.mx",
            "password": "pass123",
            "rol": "secretaria",
        },
    )
    assert resp.status_code == 201
    assert resp.json()["rol"] == "secretaria"


def test_register_duplicate_email(client: TestClient, auth_headers, admin_user):
    resp = client.post(
        "/api/v1/auth/register",
        headers=auth_headers,
        json={
            "nombre": "Dup",
            "apellidos": "User",
            "email": "admin@test.mx",
            "password": "pass123",
            "rol": "feligres",
        },
    )
    assert resp.status_code == 400


def test_refresh_token(client: TestClient, admin_user):
    login = client.post(
        "/api/v1/auth/login",
        data={"username": "admin@test.mx", "password": "admin123"},
    )
    refresh_token = login.json()["refresh_token"]
    resp = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_change_password(client: TestClient, auth_headers):
    resp = client.post(
        "/api/v1/auth/cambiar-password",
        headers=auth_headers,
        json={"password_actual": "admin123", "password_nuevo": "nuevo456"},
    )
    assert resp.status_code == 200


def test_change_password_wrong_current(client: TestClient, auth_headers):
    resp = client.post(
        "/api/v1/auth/cambiar-password",
        headers=auth_headers,
        json={"password_actual": "incorrecto", "password_nuevo": "nuevo456"},
    )
    assert resp.status_code == 400
