"""Casos de uso de tarefas no quadro Kanban."""

from typing import Dict, List, Optional

from app.domain.entities import Task, TaskStatus, utc_now
from app.domain.exceptions import AuthorizationError, NotFoundError, ValidationError
from app.domain.repositories import ProjectRepository, TaskRepository
from app.services.project_service import ProjectService


class TaskService:
    """Orquestra criação, edição, movimentação e exclusão de tarefas."""

    def __init__(self, task_repo: TaskRepository, project_repo: ProjectRepository) -> None:
        self._task_repo = task_repo
        self._project_repo = project_repo

    def _ensure_member(self, project_id: int, user_id: int) -> None:
        if not self._project_repo.get_member(project_id, user_id):
            raise AuthorizationError("Você não é membro deste projeto.")

    def _validate_assignee(self, project_id: int, assignee_id: Optional[int]) -> None:
        if assignee_id is not None and not self._project_repo.get_member(project_id, assignee_id):
            raise ValidationError("O responsável deve ser membro do projeto.")

    def create_task(
        self,
        project_id: int,
        user_id: int,
        title: str,
        description: str = "",
        status: str = "todo",
        assignee_id: Optional[int] = None,
    ) -> Dict:
        """Cria uma nova tarefa no projeto e retorna com o progresso atualizado."""
        if not self._project_repo.get_by_id(project_id):
            raise NotFoundError("Projeto não encontrado.")
        self._ensure_member(project_id, user_id)

        clean_title = (title or "").strip()
        if not clean_title:
            raise ValidationError("O título da tarefa é obrigatório.")

        try:
            parsed_status = TaskStatus.from_str(status)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc

        self._validate_assignee(project_id, assignee_id)

        task = self._task_repo.create(
            Task(
                id=None,
                project_id=project_id,
                title=clean_title,
                description=(description or "").strip(),
                status=parsed_status,
                assignee_id=assignee_id,
                created_by=user_id,
            )
        )
        progress = ProjectService.calculate_progress(self._task_repo.list_by_project(project_id))
        return {"task": task, "progress": progress}

    def update_task(
        self,
        task_id: int,
        user_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        assignee_id: Optional[int] = None,
        clear_assignee: bool = False,
    ) -> Task:
        """Atualiza dados de uma tarefa existente."""
        task = self._task_repo.get_by_id(task_id)
        if not task:
            raise NotFoundError("Tarefa não encontrada.")
        self._ensure_member(task.project_id, user_id)

        if title is not None:
            clean_title = title.strip()
            if not clean_title:
                raise ValidationError("O título da tarefa não pode ficar vazio.")
            task.title = clean_title
        if description is not None:
            task.description = description.strip()
        if clear_assignee:
            task.assignee_id = None
        elif assignee_id is not None:
            self._validate_assignee(task.project_id, assignee_id)
            task.assignee_id = assignee_id

        task.updated_at = utc_now()
        return self._task_repo.update(task)

    def move_task(self, task_id: int, new_status: str, user_id: int) -> Dict:
        """Move uma tarefa entre To Do, Doing e Done e recalcula o progresso."""
        task = self._task_repo.get_by_id(task_id)
        if not task:
            raise NotFoundError("Tarefa não encontrada.")
        self._ensure_member(task.project_id, user_id)

        try:
            parsed_status = TaskStatus.from_str(new_status)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc

        task.status = parsed_status
        task.updated_at = utc_now()
        updated = self._task_repo.update(task)
        progress = ProjectService.calculate_progress(
            self._task_repo.list_by_project(task.project_id)
        )
        return {"task": updated, "progress": progress}

    def delete_task(self, task_id: int, user_id: int) -> Dict:
        """Exclui uma tarefa e retorna o progresso atualizado do projeto."""
        task = self._task_repo.get_by_id(task_id)
        if not task:
            raise NotFoundError("Tarefa não encontrada.")
        self._ensure_member(task.project_id, user_id)

        project_id = task.project_id
        self._task_repo.delete(task_id)
        progress = ProjectService.calculate_progress(self._task_repo.list_by_project(project_id))
        return {"progress": progress}

    def list_tasks(
        self,
        project_id: int,
        user_id: int,
        status: Optional[str] = None,
        assignee_id: Optional[int] = None,
        search: Optional[str] = None,
    ) -> List[Task]:
        """Lista tarefas de um projeto com filtros opcionais."""
        self._ensure_member(project_id, user_id)
        tasks = self._task_repo.list_by_project(project_id)

        if status:
            try:
                target_status = TaskStatus.from_str(status)
            except ValueError as exc:
                raise ValidationError(str(exc)) from exc
            tasks = [t for t in tasks if t.status == target_status]

        if assignee_id is not None:
            tasks = [t for t in tasks if t.assignee_id == assignee_id]

        if search:
            term = search.strip().lower()
            tasks = [
                t
                for t in tasks
                if term in t.title.lower() or term in (t.description or "").lower()
            ]
        return tasks
