import pytest
from fastapi.testclient import TestClient

from src.api.main import create_app


@pytest.fixture()
def client():
    app = create_app(con_seed=True)
    with TestClient(app) as cliente:
        yield cliente


def _login(client, carnet="GM251189", password="123456"):
    respuesta = client.post(
        "/api/auth/login",
        json={"carnet": carnet, "password": password},
    )
    assert respuesta.status_code == 200
    return respuesta.json()["token"]


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    respuesta = client.get("/api/health")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok", "estudiantes": 9}


def test_login_correcto(client):
    respuesta = client.post(
        "/api/auth/login",
        json={"carnet": "GM251189", "password": "123456"},
    )
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["token"]
    assert datos["estudiante"]["carnet"] == "GM251189"
    assert "password_hash" not in datos["estudiante"]


def test_login_password_incorrecta(client):
    respuesta = client.post(
        "/api/auth/login",
        json={"carnet": "GM251189", "password": "incorrecta"},
    )
    assert respuesta.status_code == 401


def test_me_sin_token(client):
    respuesta = client.get("/api/auth/me")
    assert respuesta.status_code == 401


def test_me_con_token(client):
    token = _login(client)
    respuesta = client.get("/api/auth/me", headers=_auth(token))
    assert respuesta.status_code == 200
    assert respuesta.json()["carnet"] == "GM251189"


def test_logout_invalida_token(client):
    token = _login(client)

    respuesta = client.post("/api/auth/logout", headers=_auth(token))
    assert respuesta.status_code == 204

    respuesta = client.get("/api/auth/me", headers=_auth(token))
    assert respuesta.status_code == 401


def test_registro_carnet_repetido(client):
    respuesta = client.post(
        "/api/auth/registro",
        json={
            "carnet": "GM251189",
            "nombre": "Otra Persona",
            "carrera": "Ingeniería",
            "password": "123456",
        },
    )
    assert respuesta.status_code == 409


def test_buscar_por_materia(client):
    token = _login(client)
    respuesta = client.get(
        "/api/estudiantes?q=PED",
        headers=_auth(token),
    )
    assert respuesta.status_code == 200
    carnets = [estudiante["carnet"] for estudiante in respuesta.json()]
    assert len(carnets) == 6
    assert "GM251189" in carnets


def test_editar_perfil_propio(client):
    token = _login(client)
    respuesta = client.patch(
        "/api/estudiantes/GM251189",
        headers=_auth(token),
        json={"ciclo": "Ciclo 6"},
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["ciclo"] == "Ciclo 6"


def test_editar_perfil_ajeno(client):
    token = _login(client)
    respuesta = client.patch(
        "/api/estudiantes/QR250309",
        headers=_auth(token),
        json={"ciclo": "Ciclo 9"},
    )
    assert respuesta.status_code == 403


def test_amigos(client):
    token = _login(client)
    respuesta = client.get(
        "/api/estudiantes/GM251189/amigos",
        headers=_auth(token),
    )
    assert respuesta.status_code == 200
    carnets = [estudiante["carnet"] for estudiante in respuesta.json()]
    assert carnets == ["A1251265", "PR242129"]