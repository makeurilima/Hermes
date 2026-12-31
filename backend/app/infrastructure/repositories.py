"""Implementações SQLAlchemy dos repositórios definidos no domínio."""

from typing import List, Optional

from app.domain.entities import Project, ProjectMember, ProjectRole, Task, TaskStatus, User
from app.domain.repositories import ProjectRepository, TaskRepository, UserRepository
from app.infrastructure.db import db
from app.infrastructure.models import (
    ProjectMemberModel,
    ProjectModel,
    TaskModel,
    UserModel,
)


def _to_user(model: UserModel) -> User:
    return User(
        id=model.id,
        name=model.name,
        email=model.email,
        password_hash=model.password_hash,
        created_at=model.created_at,
    )


def _to_project(model: ProjectModel) -> Project:
    return Project(
        id=model.id,
        name=model.name,
        description=model.description or "",
        created_by=model.created_by,
        created_at=model.created_at,
    )


def _to_member(model: ProjectMemberModel) -> ProjectMember:
    return ProjectMember(
        id=model.id,
        project_id=model.project_id,
        user_id=model.user_id,
        role=ProjectRole.from_str(model.role),
        joined_at=model.joined_at,
        user_name=model.user.name if model.user else None,
        user_email=model.user.email if model.user else None,
    )


def _to_task(model: TaskModel) -> Task:
    return Task(
        id=model.id,
        project_id=model.project_id,
        title=model.title,
        description=model.description or "",
        status=TaskStatus.from_str(model.status),
        assignee_id=model.assignee_id,
        created_by=model.created_by,
        created_at=model.created_at,
        updated_at=model.updated_at,
        assignee_name=model.assignee.name if model.assignee else None,
    )


class SqlAlchemyUserRepository(UserRepository):
    """Repositório de usuários baseado em SQLAlchemy."""

    def create(self, user: User) -> User:
        model = UserModel(name=user.name, email=user.email, password_hash=user.password_hash)
        db.session.add(model)
        db.session.commit()
        return _to_user(model)

    def get_by_id(self, user_id: int) -> Optional[User]:
        model = db.session.get(UserModel, user_id)
        return _to_user(model) if model else None

    def get_by_email(self, email: str) -> Optional[User]:
        model = UserModel.query.filter_by(email=email).first()
        return _to_user(model) if model else None

    def update(self, user: User) -> User:
        model = db.session.get(UserModel, user.id)
        if not model:
            raise ValueError("Usuário não encontrado para atualização.")
        model.name = user.name
        model.password_hash = user.password_hash
        db.session.commit()
        return _to_user(model)


class SqlAlchemyProjectRepository(ProjectRepository):
    """Repositório de projetos e membros baseado em SQLAlchemy."""

    def create(self, project: Project) -> Project:
        model = ProjectModel(
            name=project.name,
            description=project.description,
            created_by=project.created_by,
        )
        db.session.add(model)
        db.session.commit()
        return _to_project(model)

    def get_by_id(self, project_id: int) -> Optional[Project]:
        model = db.session.get(ProjectModel, project_id)
        return _to_project(model) if model else None

    def list_by_user(self, user_id: int) -> List[Project]:
        models = (
            ProjectModel.query.join(ProjectMemberModel)
            .filter(ProjectMemberModel.user_id == user_id)
            .order_by(ProjectModel.created_at.desc())
            .all()
        )
        return [_to_project(m) for m in models]

    def update(self, project: Project) -> Project:
        model = db.session.get(ProjectModel, project.id)
        if not model:
            raise ValueError("Projeto não encontrado para atualização.")
        model.name = project.name
        model.description = project.description
        db.session.commit()
        return _to_project(model)

    def delete(self, project_id: int) -> None:
        model = db.session.get(ProjectModel, project_id)
        if model:
            db.session.delete(model)
            db.session.commit()

    def add_member(self, member: ProjectMember) -> ProjectMember:
        model = ProjectMemberModel(
            project_id=member.project_id,
            user_id=member.user_id,
            role=member.role.value,
        )
        db.session.add(model)
        db.session.commit()
        db.session.refresh(model)
        return _to_member(model)

    def get_member(self, project_id: int, user_id: int) -> Optional[ProjectMember]:
        model = ProjectMemberModel.query.filter_by(
            project_id=project_id, user_id=user_id
        ).first()
        return _to_member(model) if model else None

    def list_members(self, project_id: int) -> List[ProjectMember]:
        models = (
            ProjectMemberModel.query.filter_by(project_id=project_id)
            .order_by(ProjectMemberModel.joined_at.asc())
            .all()
        )
        return [_to_member(m) for m in models]

    def update_member_role(self, project_id: int, user_id: int, role: ProjectRole) -> ProjectMember:
        model = ProjectMemberModel.query.filter_by(
            project_id=project_id, user_id=user_id
        ).first()
        if not model:
            raise ValueError("Membro não encontrado para atualização.")
        model.role = role.value
        db.session.commit()
        return _to_member(model)

    def remove_member(self, project_id: int, user_id: int) -> None:
        model = ProjectMemberModel.query.filter_by(
            project_id=project_id, user_id=user_id
        ).first()
        if model:
            db.session.delete(model)
            db.session.commit()


class SqlAlchemyTaskRepository(TaskRepository):
    """Repositório de tarefas baseado em SQLAlchemy."""

    def create(self, task: Task) -> Task:
        model = TaskModel(
            project_id=task.project_id,
            title=task.title,
            description=task.description,
            status=task.status.value,
            assignee_id=task.assignee_id,
            created_by=task.created_by,
        )
        db.session.add(model)
        db.session.commit()
        db.session.refresh(model)
        return _to_task(model)

    def get_by_id(self, task_id: int) -> Optional[Task]:
        model = db.session.get(TaskModel, task_id)
        return _to_task(model) if model else None

    def list_by_project(self, project_id: int) -> List[Task]:
        models = (
            TaskModel.query.filter_by(project_id=project_id)
            .order_by(TaskModel.updated_at.desc(), TaskModel.id.desc())
            .all()
        )
        return [_to_task(m) for m in models]

    def update(self, task: Task) -> Task:
        model = db.session.get(TaskModel, task.id)
        if not model:
            raise ValueError("Tarefa não encontrada para atualização.")
        model.title = task.title
        model.description = task.description
        model.status = task.status.value
        model.assignee_id = task.assignee_id
        model.updated_at = task.updated_at
        db.session.commit()
        db.session.refresh(model)
        return _to_task(model)

    def delete(self, task_id: int) -> None:
        model = db.session.get(TaskModel, task_id)
        if model:
            db.session.delete(model)
            db.session.commit()
