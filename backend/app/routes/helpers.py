"""Utilitários HTTP para controllers Flask."""

from functools import wraps
from typing import Any, Callable, Dict

from flask import jsonify, request, session

from app.domain.exceptions import AuthenticationError, ValidationError


def get_json_body() -> Dict[str, Any]:
    """Lê o corpo JSON da requisição ou lança ValidationError."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Payload JSON inválido ou ausente.")
    return data


def require_auth(fn: Callable) -> Callable:
    """Decorator que garante sessão autenticada nas rotas da API."""

    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        user_id = session.get("user_id")
        if not user_id:
            raise AuthenticationError("Autenticação necessária.")
        return fn(*args, **kwargs)

    return wrapper


def current_user_id() -> int:
    """Retorna o ID do usuário autenticado na sessão atual."""
    user_id = session.get("user_id")
    if not user_id:
        raise AuthenticationError("Autenticação necessária.")
    return int(user_id)


def error_response(message: str, status_code: int):
    """Retorna resposta JSON padronizada de erro."""
    return jsonify({"error": message}), status_code
