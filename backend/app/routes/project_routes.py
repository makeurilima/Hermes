"""Rotas REST de projetos colaborativos e gestão de membros."""

from flask import Blueprint, current_app, jsonify

from app.routes.helpers import current_user_id, get_json_body, require_auth
from app.routes.serializers import (
    serialize_member,
    serialize_progress,
    serialize_project,
    serialize_task,
)

projects_bp = Blueprint("projects", __name__, url_prefix="/api/projects")


@projects_bp.get("")
@require_auth
def list_projects():
    """Lista os projetos dos quais o usuário participa."""
    items = current_app.extensions["project_service"].list_user_projects(current_user_id())
    return jsonify(
        {
            "projects": [
                {
                    **serialize_project(item["project"]),
                    "role": item["role"],
                    "progress": serialize_progress(item["progress"]),
                }
                for item in items
            ]
        }
    ), 200


@projects_bp.post("")
@require_auth
def create_project():
    """Cria um novo projeto colaborativo."""
    data = get_json_body()
    result = current_app.extensions["project_service"].create_project(
        name=data.get("name", ""),
        description=data.get("description", ""),
        user_id=current_user_id(),
    )
    return jsonify(
        {
            "project": {
                **serialize_project(result["project"]),
                "role": result["role"],
                "progress": serialize_progress(result["progress"]),
            }
        }
    ), 201


@projects_bp.get("/<int:project_id>/board")
@require_auth
def get_board(project_id: int):
    """Retorna o quadro Kanban completo do projeto."""
    board = current_app.extensions["project_service"].get_project_board(
        project_id=project_id,
        user_id=current_user_id(),
    )
    return jsonify(
        {
            "project": serialize_project(board["project"]),
            "current_role": board["current_role"],
            "members": [serialize_member(m) for m in board["members"]],
            "tasks": [serialize_task(t) for t in board["tasks"]],
            "progress": serialize_progress(board["progress"]),
        }
    ), 200


@projects_bp.patch("/<int:project_id>")
@require_auth
def update_project(project_id: int):
    """Atualiza nome ou descrição do projeto."""
    data = get_json_body()
    project = current_app.extensions["project_service"].update_project(
        project_id=project_id,
        user_id=current_user_id(),
        name=data.get("name"),
        description=data.get("description"),
    )
    return jsonify({"project": serialize_project(project)}), 200


@projects_bp.delete("/<int:project_id>")
@require_auth
def delete_project(project_id: int):
    """Exclui um projeto."""
    current_app.extensions["project_service"].delete_project(
        project_id=project_id,
        user_id=current_user_id(),
    )
    return jsonify({"message": "Projeto excluído com sucesso."}), 200


@projects_bp.post("/<int:project_id>/members")
@require_auth
def add_member(project_id: int):
    """Adiciona um membro ao projeto pelo e-mail."""
    data = get_json_body()
    member = current_app.extensions["project_service"].add_member(
        project_id=project_id,
        actor_user_id=current_user_id(),
        member_email=data.get("email", ""),
        role=data.get("role", "member"),
    )
    return jsonify({"member": serialize_member(member)}), 201


@projects_bp.delete("/<int:project_id>/members/<int:target_user_id>")
@require_auth
def remove_member(project_id: int, target_user_id: int):
    """Remove um membro do projeto."""
    current_app.extensions["project_service"].remove_member(
        project_id=project_id,
        actor_user_id=current_user_id(),
        target_user_id=target_user_id,
    )
    return jsonify({"message": "Membro removido com sucesso."}), 200
