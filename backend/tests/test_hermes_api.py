"""Testes de integração da API REST Flask do Hermes."""

import pytest

from app import create_app
from app.infrastructure.db import db


@pytest.fixture()
def client():
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "SECRET_KEY": "test-secret",
        }
    )
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_health_and_frontend_route(client):
    assert client.get("/health").status_code == 200
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Hermes" in resp.data


def test_full_collaborative_kanban_flow(client):
    # 1. Cadastro do usuário 1 (admin do projeto)
    reg1 = client.post(
        "/api/auth/register",
        json={"name": "Alice", "email": "alice@hermes.dev", "password": "secret123"},
    )
    assert reg1.status_code == 201

    # 2. Cadastro do usuário 2 (membro convidado)
    reg2 = client.post(
        "/api/auth/register",
        json={"name": "Bob", "email": "bob@hermes.dev", "password": "secret123"},
    )
    assert reg2.status_code == 201
    bob_id = reg2.get_json()["user"]["id"]

    # 3. Login como Alice
    login = client.post(
        "/api/auth/login",
        json={"email": "alice@hermes.dev", "password": "secret123"},
    )
    assert login.status_code == 200

    # 4. Criar projeto
    proj_resp = client.post(
        "/api/projects",
        json={"name": "Hermes V1", "description": "Quadro Kanban colaborativo"},
    )
    assert proj_resp.status_code == 201
    project_id = proj_resp.get_json()["project"]["id"]

    # 5. Adicionar Bob como membro
    mem_resp = client.post(
        f"/api/projects/{project_id}/members",
        json={"email": "bob@hermes.dev", "role": "member"},
    )
    assert mem_resp.status_code == 201

    # 6. Criar tarefa atribuída a Bob em To Do
    task_resp = client.post(
        f"/api/projects/{project_id}/tasks",
        json={
            "title": "Configurar Docker",
            "description": "Criar compose com MySQL",
            "status": "todo",
            "assignee_id": bob_id,
        },
    )
    assert task_resp.status_code == 201
    task_id = task_resp.get_json()["task"]["id"]
    assert task_resp.get_json()["progress"]["state"] == "pending"

    # 7. Mover tarefa para Doing -> Done
    doing_resp = client.patch(f"/api/tasks/{task_id}/status", json={"status": "doing"})
    assert doing_resp.status_code == 200
    assert doing_resp.get_json()["progress"]["state"] == "in_progress"

    done_resp = client.patch(f"/api/tasks/{task_id}/status", json={"status": "done"})
    assert done_resp.status_code == 200
    assert done_resp.get_json()["progress"]["state"] == "completed"
    assert done_resp.get_json()["progress"]["percent_done"] == 100

    # 8. Consultar quadro completo
    board_resp = client.get(f"/api/projects/{project_id}/board")
    assert board_resp.status_code == 200
    board_data = board_resp.get_json()
    assert len(board_data["members"]) == 2
    assert len(board_data["tasks"]) == 1
    assert board_data["tasks"][0]["assignee_name"] == "Bob"
