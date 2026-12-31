"""Serializadores JSON para entidades do domínio."""

from typing import Dict

from app.domain.entities import Project, ProjectMember, ProjectProgress, Task, User


def serialize_user(user: User) -> Dict:
    """Converte User para dicionário seguro (sem password_hash)."""
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


def serialize_project(project: Project) -> Dict:
    """Converte Project para dicionário."""
    return {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "created_by": project.created_by,
        "created_at": project.created_at.isoformat() if project.created_at else None,
    }


def serialize_member(member: ProjectMember) -> Dict:
    """Converte ProjectMember para dicionário."""
    return {
        "id": member.id,
        "project_id": member.project_id,
        "user_id": member.user_id,
        "role": member.role.value,
        "name": member.user_name,
        "email": member.user_email,
        "joined_at": member.joined_at.isoformat() if member.joined_at else None,
    }


def serialize_task(task: Task) -> Dict:
    """Converte Task para dicionário."""
    return {
        "id": task.id,
        "project_id": task.project_id,
        "title": task.title,
        "description": task.description,
        "status": task.status.value,
        "assignee_id": task.assignee_id,
        "assignee_name": task.assignee_name,
        "created_by": task.created_by,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "updated_at": task.updated_at.isoformat() if task.updated_at else None,
    }


def serialize_progress(progress: ProjectProgress) -> Dict:
    """Converte ProjectProgress para dicionário."""
    return {
        "total": progress.total,
        "todo": progress.todo,
        "doing": progress.doing,
        "done": progress.done,
        "percent_done": progress.percent_done,
        "state": progress.state,
    }
