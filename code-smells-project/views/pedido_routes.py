"""Rotas HTTP de pedidos."""
from flask import Blueprint, current_app, jsonify, request

from models.database import get_db

bp = Blueprint("pedidos", __name__)


def _controller():
    return current_app.extensions["pedido_controller"]


@bp.post("/pedidos")
def criar_pedido():
    resultado = _controller().criar(get_db(), request.get_json(silent=True))
    return jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


@bp.get("/pedidos")
def listar_todos_pedidos():
    return jsonify({"dados": _controller().listar_todos(get_db()), "sucesso": True}), 200


@bp.get("/pedidos/usuario/<int:usuario_id>")
def listar_pedidos_usuario(usuario_id):
    return jsonify({"dados": _controller().listar_por_usuario(get_db(), usuario_id), "sucesso": True}), 200


@bp.put("/pedidos/<int:pedido_id>/status")
def atualizar_status_pedido(pedido_id):
    _controller().atualizar_status(get_db(), pedido_id, request.get_json(silent=True))
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
