"""Configurações da aplicação Flask."""

import os


class Config:
    """Configuração padrão carregada de variáveis de ambiente."""

    SECRET_KEY = os.getenv("SECRET_KEY", "hermes-dev-secret-key")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///hermes_local.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
