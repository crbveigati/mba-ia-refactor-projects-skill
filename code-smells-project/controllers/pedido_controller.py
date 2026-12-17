"""Fluxo dos casos de uso de pedidos."""
from controllers.validators import exigir_corpo
from middlewares.error_handler import AppError
from models import pedido_model, produto_model
from models.constants import STATUS_PEDIDO_VALIDOS


class PedidoController:
    def __init__(self, notificacoes):
        self._notificacoes = notificacoes

    def criar(self, db, dados):
        dados = exigir_corpo(dados)
        usuario_id = dados.get("usuario_id")
        itens = dados.get("itens", [])
        if not usuario_id:
            raise AppError("Usuario ID é obrigatório")
        if not itens or not isinstance(itens, list):
            raise AppError("Pedido deve ter pelo menos 1 item")
        for item in itens:
            qtd = item.get("quantidade") if isinstance(item, dict) else None
            if isinstance(qtd, bool) or not isinstance(qtd, int) or qtd <= 0:
                raise AppError("Quantidade inválida", 400, {"sucesso": False})

        produtos = produto_model.buscar_por_ids(db, {i.get("produto_id") for i in itens})
        for item in itens:
            produto = produtos.get(item.get("produto_id"))
            if produto is None:
                raise AppError("Produto " + str(item.get("produto_id")) + " não encontrado", 400, {"sucesso": False})
            if produto["estoque"] < item["quantidade"]:
                raise AppError("Estoque insuficiente para " + produto["nome"], 400, {"sucesso": False})
            item["nome"] = produto["nome"]

        precos = {pid: p["preco"] for pid, p in produtos.items()}
        try:
            resultado = pedido_model.criar(db, usuario_id, itens, precos)
        except pedido_model.EstoqueInsuficiente as exc:
            raise AppError("Estoque insuficiente para " + exc.nome_produto, 400, {"sucesso": False})
        self._notificacoes.pedido_criado(resultado["pedido_id"], usuario_id)
        return resultado

    def listar_todos(self, db):
        return pedido_model.listar_todos(db)

    def listar_por_usuario(self, db, usuario_id):
        return pedido_model.listar_por_usuario(db, usuario_id)

    def atualizar_status(self, db, pedido_id, dados):
        dados = dados if isinstance(dados, dict) else {}
        novo_status = dados.get("status", "")
        if novo_status not in STATUS_PEDIDO_VALIDOS:
            raise AppError("Status inválido")
        pedido_model.atualizar_status(db, pedido_id, novo_status)
        self._notificacoes.status_alterado(pedido_id, novo_status)
