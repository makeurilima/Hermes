"""Exceções de domínio independentes de HTTP ou banco de dados."""


class DomainError(Exception):
    """Classe base para erros de negócio do domínio."""


class ValidationError(DomainError):
    """Dados de entrada inválidos."""


class AuthenticationError(DomainError):
    """Falha de autenticação."""


class AuthorizationError(DomainError):
    """Usuário sem permissão para a operação."""


class NotFoundError(DomainError):
    """Recurso solicitado não encontrado."""


class ConflictError(DomainError):
    """Conflito de unicidade ou estado."""
