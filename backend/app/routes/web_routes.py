"""Rota web principal para servir a interface Bootstrap do Hermes."""

from flask import Blueprint, jsonify, render_template

web_bp = Blueprint("web", __name__)


@web_bp.get("/")
def index():
    """Renderiza a página única interativa do quadro Kanban."""
    return render_template("index.html")


@web_bp.get("/health")
def health():
    """Endpoint de verificação de saúde da API."""
    return jsonify({"status": "ok"}), 200
