"""Rotas HTTP de relatórios."""
from flask import Blueprint, jsonify

from controllers import relatorio_controller
from models.database import get_db

bp = Blueprint("relatorios", __name__)


@bp.get("/relatorios/vendas")
def relatorio_vendas():
    return jsonify({"dados": relatorio_controller.vendas(get_db()), "sucesso": True}), 200
