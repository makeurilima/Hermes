"""Contratos (interfaces) de repositório para inversão de dependência."""

from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities import Project, ProjectMember, ProjectRole, Task, User


class UserRepository(ABC):
    """Contrato de persistência para usuários."""

    @abstractmethod
    def create(self, user: User) -> User:
        """Persiste um novo usuário e retorna com ID preenchido."""

    @abstractmethod
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Busca usuário por ID."""

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        """Busca usuário por e-mail."""

    @abstractmethod
    def update(self, user: User) -> User:
        """Atualiza dados do usuário."""


class ProjectRepository(ABC):
    """Contrato de persistência para projetos e seus membros."""

    @abstractmethod
    def create(self, project: Project) -> Project:
        """Persiste um novo projeto e retorna com ID preenchido."""

    @abstractmethod
    def get_by_id(self, project_id: int) -> Optional[Project]:
        """Busca projeto por ID."""

    @abstractmethod
    def list_by_user(self, user_id: int) -> List[Project]:
        """Lista todos os projetos dos quais o usuário é membro."""

    @abstractmethod
    def update(self, project: Project) -> Project:
        """Atualiza dados do projeto."""

    @abstractmethod
    def delete(self, project_id: int) -> None:
        """Remove o projeto."""

    @abstractmethod
    def add_member(self, member: ProjectMember) -> ProjectMember:
        """Adiciona um membro ao projeto."""

    @abstractmethod
    def get_member(self, project_id: int, user_id: int) -> Optional[ProjectMember]:
        """Retorna a associação de um usuário em um projeto."""

    @abstractmethod
    def list_members(self, project_id: int) -> List[ProjectMember]:
        """Lista todos os membros de um projeto."""

    @abstractmethod
    def update_member_role(self, project_id: int, user_id: int, role: ProjectRole) -> ProjectMember:
        """Atualiza o papel de um membro no projeto."""

    @abstractmethod
    def remove_member(self, project_id: int, user_id: int) -> None:
        """Remove um membro do projeto."""


class TaskRepository(ABC):
    """Contrato de persistência para tarefas."""

    @abstractmethod
    def create(self, task: Task) -> Task:
        """Persiste uma nova tarefa e retorna com ID preenchido."""

    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[Task]:
        """Busca tarefa por ID."""

    @abstractmethod
    def list_by_project(self, project_id: int) -> List[Task]:
        """Lista todas as tarefas de um projeto."""

    @abstractmethod
    def update(self, task: Task) -> Task:
        """Atualiza uma tarefa existente."""

    @abstractmethod
    def delete(self, task_id: int) -> None:
        """Remove uma tarefa."""
