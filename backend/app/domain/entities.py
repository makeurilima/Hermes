"""Entidades e objetos de valor puros do domínio Hermes (sem dependência de framework)."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional


def utc_now() -> datetime:
    """Retorna o timestamp UTC atual."""
    return datetime.now(timezone.utc)


class TaskStatus(str, Enum):
    """Estados possíveis de uma tarefa no quadro Kanban."""

    TODO = "todo"
    DOING = "doing"
    DONE = "done"

    @classmethod
    def from_str(cls, value: str) -> "TaskStatus":
        """Converte uma string para TaskStatus ou lança ValueError."""
        normalized = (value or "").strip().lower()
        for status in cls:
            if status.value == normalized:
                return status
        raise ValueError(f"Status inválido: '{value}'. Valores permitidos: todo, doing, done.")


class ProjectRole(str, Enum):
    """Papéis de um membro dentro de um projeto."""

    ADMIN = "admin"
    MEMBER = "member"

    @classmethod
    def from_str(cls, value: str) -> "ProjectRole":
        """Converte uma string para ProjectRole ou lança ValueError."""
        normalized = (value or "").strip().lower()
        for role in cls:
            if role.value == normalized:
                return role
        raise ValueError(f"Papel inválido: '{value}'. Valores permitidos: admin, member.")


@dataclass
class User:
    """Entidade de usuário."""

    id: Optional[int]
    name: str
    email: str
    password_hash: str
    created_at: datetime = field(default_factory=utc_now)


@dataclass
class Project:
    """Entidade de projeto colaborativo."""

    id: Optional[int]
    name: str
    description: str
    created_by: int
    created_at: datetime = field(default_factory=utc_now)


@dataclass
class ProjectMember:
    """Associação N:N entre usuário e projeto."""

    id: Optional[int]
    project_id: int
    user_id: int
    role: ProjectRole = ProjectRole.MEMBER
    joined_at: datetime = field(default_factory=utc_now)
    user_name: Optional[str] = None
    user_email: Optional[str] = None


@dataclass
class Task:
    """Entidade de tarefa no quadro Kanban."""

    id: Optional[int]
    project_id: int
    title: str
    description: str
    status: TaskStatus = TaskStatus.TODO
    assignee_id: Optional[int] = None
    created_by: int = 0
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)
    assignee_name: Optional[str] = None


@dataclass(frozen=True)
class ProjectProgress:
    """Métricas calculadas de progresso de um projeto."""

    total: int
    todo: int
    doing: int
    done: int
    percent_done: int
    state: str
