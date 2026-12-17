"""Rotas de sistema: index, health e administração (protegida)."""
from flask import Blueprint, current_app, jsonify, request

from controllers import sistema_controller
from middlewares.auth import require_admin
from models.database import get_db

bp = Blueprint("sistema", __name__)


@bp.get("/")
def index():
    return jsonify(sistema_controller.index())


@bp.get("/health")
def health_check():
    cfg = current_app.config
    return jsonify(sistema_controller.health(get_db(), cfg["APP_VERSION"], cfg["APP_ENV"])), 200


@bp.post("/admin/reset-db")
@require_admin
def reset_database():
    sistema_controller.reset_db(get_db())
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200


@bp.post("/admin/query")
@require_admin
def executar_query():
    dados = sistema_controller.executar_consulta(get_db(), request.get_json(silent=True))
    return jsonify({"dados": dados, "sucesso": True}), 200
