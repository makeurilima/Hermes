"""Rotas REST de autenticação e perfil do usuário."""

from flask import Blueprint, current_app, jsonify, session

from app.routes.helpers import current_user_id, get_json_body, require_auth
from app.routes.serializers import serialize_user

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    """Cadastra um novo usuário e inicia sessão."""
    data = get_json_body()
    user = current_app.extensions["auth_service"].register_user(
        name=data.get("name", ""),
        email=data.get("email", ""),
        password=data.get("password", ""),
    )
    session["user_id"] = user.id
    return jsonify({"user": serialize_user(user)}), 201


@auth_bp.post("/login")
def login():
    """Autentica um usuário existente."""
    data = get_json_body()
    user = current_app.extensions["auth_service"].authenticate_user(
        email=data.get("email", ""),
        password=data.get("password", ""),
    )
    session["user_id"] = user.id
    return jsonify({"user": serialize_user(user)}), 200


@auth_bp.post("/logout")
def logout():
    """Encerra a sessão atual."""
    session.clear()
    return jsonify({"message": "Sessão encerrada com sucesso."}), 200


@auth_bp.get("/me")
@require_auth
def get_me():
    """Retorna o perfil do usuário autenticado."""
    user = current_app.extensions["auth_service"].get_user(current_user_id())
    return jsonify({"user": serialize_user(user)}), 200


@auth_bp.patch("/me")
@require_auth
def update_me():
    """Atualiza nome e/ou senha do usuário autenticado."""
    data = get_json_body()
    user = current_app.extensions["auth_service"].update_profile(
        user_id=current_user_id(),
        name=data.get("name"),
        new_password=data.get("password"),
    )
    return jsonify({"user": serialize_user(user)}), 200
