"""Casos de uso de autenticação e perfil de usuário."""

from typing import Callable, Optional

from app.domain.entities import User
from app.domain.exceptions import (
    AuthenticationError,
    ConflictError,
    NotFoundError,
    ValidationError,
)
from app.domain.repositories import UserRepository


class AuthService:
    """Orquestra cadastro, login e atualização de perfil."""

    def __init__(
        self,
        user_repo: UserRepository,
        hash_password: Callable[[str], str],
        verify_password: Callable[[str, str], bool],
    ) -> None:
        self._user_repo = user_repo
        self._hash_password = hash_password
        self._verify_password = verify_password

    def register_user(self, name: str, email: str, password: str) -> User:
        """Cadastra um novo usuário garantindo unicidade de e-mail."""
        clean_name = (name or "").strip()
        clean_email = (email or "").strip().lower()
        if not clean_name:
            raise ValidationError("O nome do usuário é obrigatório.")
        if "@" not in clean_email or "." not in clean_email:
            raise ValidationError("Informe um e-mail válido.")
        if not password or len(password) < 6:
            raise ValidationError("A senha deve ter pelo menos 6 caracteres.")

        if self._user_repo.get_by_email(clean_email):
            raise ConflictError("Já existe uma conta cadastrada com este e-mail.")

        user = User(
            id=None,
            name=clean_name,
            email=clean_email,
            password_hash=self._hash_password(password),
        )
        return self._user_repo.create(user)

    def authenticate_user(self, email: str, password: str) -> User:
        """Valida credenciais e retorna o usuário autenticado."""
        clean_email = (email or "").strip().lower()
        if not clean_email or not password:
            raise AuthenticationError("E-mail e senha são obrigatórios.")

        user = self._user_repo.get_by_email(clean_email)
        if not user or not self._verify_password(password, user.password_hash):
            raise AuthenticationError("E-mail ou senha inválidos.")
        return user

    def get_user(self, user_id: int) -> User:
        """Retorna um usuário pelo ID."""
        user = self._user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado.")
        return user

    def update_profile(
        self,
        user_id: int,
        name: Optional[str] = None,
        new_password: Optional[str] = None,
    ) -> User:
        """Atualiza nome e/ou senha do usuário autenticado."""
        user = self.get_user(user_id)
        if name is not None:
            clean_name = name.strip()
            if not clean_name:
                raise ValidationError("O nome não pode ficar vazio.")
            user.name = clean_name
        if new_password is not None:
            if len(new_password) < 6:
                raise ValidationError("A nova senha deve ter pelo menos 6 caracteres.")
            user.password_hash = self._hash_password(new_password)
        return self._user_repo.update(user)
