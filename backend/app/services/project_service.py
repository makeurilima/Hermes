"""Casos de uso de projetos colaborativos e gestão de membros."""

from typing import Dict, List, Optional

from app.domain.entities import (
    Project,
    ProjectMember,
    ProjectProgress,
    ProjectRole,
    Task,
    TaskStatus,
)
from app.domain.exceptions import (
    AuthorizationError,
    ConflictError,
    NotFoundError,
    ValidationError,
)
from app.domain.repositories import ProjectRepository, TaskRepository, UserRepository


class ProjectService:
    """Orquestra criação, consulta, membros e progresso de projetos."""

    def __init__(
        self,
        project_repo: ProjectRepository,
        task_repo: TaskRepository,
        user_repo: UserRepository,
    ) -> None:
        self._project_repo = project_repo
        self._task_repo = task_repo
        self._user_repo = user_repo

    @staticmethod
    def calculate_progress(tasks: List[Task]) -> ProjectProgress:
        """Calcula métricas e estado visual do projeto a partir das tarefas."""
        total = len(tasks)
        todo = sum(1 for task in tasks if task.status == TaskStatus.TODO)
        doing = sum(1 for task in tasks if task.status == TaskStatus.DOING)
        done = sum(1 for task in tasks if task.status == TaskStatus.DONE)
        percent_done = round((done / total) * 100) if total > 0 else 0

        if total == 0:
            state = "empty"
        elif done == total:
            state = "completed"
        elif doing > 0 or done > 0:
            state = "in_progress"
        else:
            state = "pending"

        return ProjectProgress(
            total=total,
            todo=todo,
            doing=doing,
            done=done,
            percent_done=percent_done,
            state=state,
        )

    def _require_member(self, project_id: int, user_id: int) -> ProjectMember:
        member = self._project_repo.get_member(project_id, user_id)
        if not member:
            raise AuthorizationError("Você não tem acesso a este projeto.")
        return member

    def _require_admin(self, project_id: int, user_id: int) -> ProjectMember:
        member = self._require_member(project_id, user_id)
        if member.role != ProjectRole.ADMIN:
            raise AuthorizationError("Apenas administradores do projeto podem executar esta ação.")
        return member

    def create_project(self, name: str, description: str, user_id: int) -> Dict:
        """Cria um novo projeto e adiciona o criador como administrador."""
        clean_name = (name or "").strip()
        if not clean_name:
            raise ValidationError("O nome do projeto é obrigatório.")

        project = self._project_repo.create(
            Project(
                id=None,
                name=clean_name,
                description=(description or "").strip(),
                created_by=user_id,
            )
        )
        self._project_repo.add_member(
            ProjectMember(
                id=None,
                project_id=project.id,  # type: ignore[arg-type]
                user_id=user_id,
                role=ProjectRole.ADMIN,
            )
        )
        return {
            "project": project,
            "progress": self.calculate_progress([]),
            "role": ProjectRole.ADMIN.value,
        }

    def list_user_projects(self, user_id: int) -> List[Dict]:
        """Lista os projetos do usuário com o respectivo progresso."""
        projects = self._project_repo.list_by_user(user_id)
        result: List[Dict] = []
        for project in projects:
            tasks = self._task_repo.list_by_project(project.id)  # type: ignore[arg-type]
            member = self._project_repo.get_member(project.id, user_id)  # type: ignore[arg-type]
            result.append(
                {
                    "project": project,
                    "progress": self.calculate_progress(tasks),
                    "role": member.role.value if member else ProjectRole.MEMBER.value,
                }
            )
        return result

    def get_project_board(self, project_id: int, user_id: int) -> Dict:
        """Retorna os dados completos do quadro Kanban de um projeto."""
        project = self._project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundError("Projeto não encontrado.")

        current_member = self._require_member(project_id, user_id)
        members = self._project_repo.list_members(project_id)
        tasks = self._task_repo.list_by_project(project_id)
        progress = self.calculate_progress(tasks)

        return {
            "project": project,
            "current_role": current_member.role.value,
            "members": members,
            "tasks": tasks,
            "progress": progress,
        }

    def update_project(
        self,
        project_id: int,
        user_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Project:
        """Atualiza nome ou descrição do projeto (apenas admin)."""
        project = self._project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundError("Projeto não encontrado.")
        self._require_admin(project_id, user_id)

        if name is not None:
            clean_name = name.strip()
            if not clean_name:
                raise ValidationError("O nome do projeto não pode ficar vazio.")
            project.name = clean_name
        if description is not None:
            project.description = description.strip()
        return self._project_repo.update(project)

    def delete_project(self, project_id: int, user_id: int) -> None:
        """Remove um projeto (apenas admin)."""
        project = self._project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundError("Projeto não encontrado.")
        self._require_admin(project_id, user_id)
        self._project_repo.delete(project_id)

    def add_member(
        self,
        project_id: int,
        actor_user_id: int,
        member_email: str,
        role: str = "member",
    ) -> ProjectMember:
        """Adiciona um usuário existente ao projeto por e-mail."""
        project = self._project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundError("Projeto não encontrado.")
        self._require_admin(project_id, actor_user_id)

        try:
            parsed_role = ProjectRole.from_str(role)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc

        user = self._user_repo.get_by_email((member_email or "").strip().lower())
        if not user:
            raise NotFoundError("Nenhum usuário encontrado com este e-mail.")

        if self._project_repo.get_member(project_id, user.id):  # type: ignore[arg-type]
            raise ConflictError("Este usuário já é membro do projeto.")

        return self._project_repo.add_member(
            ProjectMember(
                id=None,
                project_id=project_id,
                user_id=user.id,  # type: ignore[arg-type]
                role=parsed_role,
                user_name=user.name,
                user_email=user.email,
            )
        )

    def remove_member(self, project_id: int, actor_user_id: int, target_user_id: int) -> None:
        """Remove um membro do projeto (impede remover o último administrador)."""
        project = self._project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundError("Projeto não encontrado.")
        self._require_admin(project_id, actor_user_id)

        target_member = self._project_repo.get_member(project_id, target_user_id)
        if not target_member:
            raise NotFoundError("Membro não encontrado neste projeto.")

        if target_member.role == ProjectRole.ADMIN:
            admins = [
                m for m in self._project_repo.list_members(project_id) if m.role == ProjectRole.ADMIN
            ]
            if len(admins) <= 1:
                raise ValidationError("O projeto deve manter pelo menos um administrador.")

        self._project_repo.remove_member(project_id, target_user_id)
