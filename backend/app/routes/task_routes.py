"""Rotas REST de tarefas do quadro Kanban."""

from flask import Blueprint, current_app, jsonify, request

from app.routes.helpers import current_user_id, get_json_body, require_auth
from app.routes.serializers import serialize_progress, serialize_task

tasks_bp = Blueprint("tasks", __name__, url_prefix="/api")


@tasks_bp.get("/projects/<int:project_id>/tasks")
@require_auth
def list_tasks(project_id: int):
    """Lista tarefas do projeto com filtros opcionais."""
    assignee_raw = request.args.get("assignee_id")
    assignee_id = int(assignee_raw) if assignee_raw and assignee_raw.isdigit() else None
    tasks = current_app.extensions["task_service"].list_tasks(
        project_id=project_id,
        user_id=current_user_id(),
        status=request.args.get("status"),
        assignee_id=assignee_id,
        search=request.args.get("q"),
    )
    return jsonify({"tasks": [serialize_task(t) for t in tasks]}), 200


@tasks_bp.post("/projects/<int:project_id>/tasks")
@require_auth
def create_task(project_id: int):
    """Cria uma nova tarefa no projeto."""
    data = get_json_body()
    assignee_raw = data.get("assignee_id")
    assignee_id = int(assignee_raw) if assignee_raw not in (None, "") else None
    result = current_app.extensions["task_service"].create_task(
        project_id=project_id,
        user_id=current_user_id(),
        title=data.get("title", ""),
        description=data.get("description", ""),
        status=data.get("status", "todo"),
        assignee_id=assignee_id,
    )
    return jsonify(
        {
            "task": serialize_task(result["task"]),
            "progress": serialize_progress(result["progress"]),
        }
    ), 201


@tasks_bp.patch("/tasks/<int:task_id>")
@require_auth
def update_task(task_id: int):
    """Atualiza título, descrição ou responsável da tarefa."""
    data = get_json_body()
    has_assignee = "assignee_id" in data
    assignee_raw = data.get("assignee_id")
    clear_assignee = has_assignee and assignee_raw in (None, "")
    assignee_id = int(assignee_raw) if has_assignee and not clear_assignee else None

    task = current_app.extensions["task_service"].update_task(
        task_id=task_id,
        user_id=current_user_id(),
        title=data.get("title"),
        description=data.get("description"),
        assignee_id=assignee_id,
        clear_assignee=clear_assignee,
    )
    return jsonify({"task": serialize_task(task)}), 200


@tasks_bp.patch("/tasks/<int:task_id>/status")
@require_auth
def move_task(task_id: int):
    """Move a tarefa entre To Do, Doing e Done."""
    data = get_json_body()
    result = current_app.extensions["task_service"].move_task(
        task_id=task_id,
        new_status=data.get("status", ""),
        user_id=current_user_id(),
    )
    return jsonify(
        {
            "task": serialize_task(result["task"]),
            "progress": serialize_progress(result["progress"]),
        }
    ), 200


@tasks_bp.delete("/tasks/<int:task_id>")
@require_auth
def delete_task(task_id: int):
    """Exclui uma tarefa do quadro."""
    result = current_app.extensions["task_service"].delete_task(
        task_id=task_id,
        user_id=current_user_id(),
    )
    return jsonify(
        {
            "message": "Tarefa excluída com sucesso.",
            "progress": serialize_progress(result["progress"]),
        }
    ), 200
