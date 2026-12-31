"""Application factory do Hermes."""

from pathlib import Path
from typing import Any, Dict, Optional

from flask import Flask
from werkzeug.security import check_password_hash, generate_password_hash

from app.config import Config
from app.domain.exceptions import (
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    NotFoundError,
    ValidationError,
)
from app.infrastructure.db import db
from app.infrastructure.repositories import (
    SqlAlchemyProjectRepository,
    SqlAlchemyTaskRepository,
    SqlAlchemyUserRepository,
)
from app.routes.auth_routes import auth_bp
from app.routes.helpers import error_response
from app.routes.project_routes import projects_bp
from app.routes.task_routes import tasks_bp
from app.routes.web_routes import web_bp
from app.services.auth_service import AuthService
from app.services.project_service import ProjectService
from app.services.task_service import TaskService

BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "frontend"


def _register_error_handlers(app: Flask) -> None:
    error_status_map = {
        ValidationError: 400,
        AuthenticationError: 401,
        AuthorizationError: 403,
        NotFoundError: 404,
        ConflictError: 409,
    }
    for exc_class, status_code in error_status_map.items():
        app.register_error_handler(
            exc_class,
            lambda exc, code=status_code: error_response(str(exc), code),
        )


def create_app(config_override: Optional[Dict[str, Any]] = None) -> Flask:
    """Cria e configura a instância Flask com injeção de dependências."""
    app = Flask(
        __name__,
        template_folder=str(FRONTEND_DIR / "templates"),
        static_folder=str(FRONTEND_DIR / "static"),
    )
    app.config.from_object(Config)
    if config_override:
        app.config.update(config_override)

    db.init_app(app)

    user_repo = SqlAlchemyUserRepository()
    project_repo = SqlAlchemyProjectRepository()
    task_repo = SqlAlchemyTaskRepository()

    app.extensions["auth_service"] = AuthService(
        user_repo=user_repo,
        hash_password=generate_password_hash,
        verify_password=lambda raw, hashed: check_password_hash(hashed, raw),
    )
    app.extensions["project_service"] = ProjectService(
        project_repo=project_repo,
        task_repo=task_repo,
        user_repo=user_repo,
    )
    app.extensions["task_service"] = TaskService(
        task_repo=task_repo,
        project_repo=project_repo,
    )

    app.register_blueprint(web_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(tasks_bp)
    _register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app
