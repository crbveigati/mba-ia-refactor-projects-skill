"""Acesso a dados de pedidos e itens (sem N+1, com transação)."""
from models import produto_model
from models.constants import STATUS_PEDIDO_INICIAL


class EstoqueInsuficiente(Exception):
    def __init__(self, nome_produto):
        super().__init__(nome_produto)
        self.nome_produto = nome_produto


def criar(db, usuario_id, itens, precos):
    """Cria pedido + itens + baixa de estoque numa única transação."""
    total = sum(precos[i["produto_id"]] * i["quantidade"] for i in itens)
    with db:  # commit no sucesso, rollback em qualquer exceção
        cur = db.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
            (usuario_id, STATUS_PEDIDO_INICIAL, total),
        )
        pedido_id = cur.lastrowid
        for item in itens:
            db.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                (pedido_id, item["produto_id"], item["quantidade"], precos[item["produto_id"]]),
            )
            if not produto_model.baixar_estoque(db, item["produto_id"], item["quantidade"]):
                raise EstoqueInsuficiente(item.get("nome", str(item["produto_id"])))
    return {"pedido_id": pedido_id, "total": total}


def _montar(db, rows):
    pedidos = [
        {
            "id": r["id"],
            "usuario_id": r["usuario_id"],
            "status": r["status"],
            "total": r["total"],
            "criado_em": r["criado_em"],
            "itens": [],
        }
        for r in rows
    ]
    if not pedidos:
        return pedidos
    por_id = {p["id"]: p for p in pedidos}
    marcadores = ",".join("?" * len(por_id))
    itens = db.execute(
        "SELECT i.pedido_id, i.produto_id, i.quantidade, i.preco_unitario, p.nome AS produto_nome "
        "FROM itens_pedido i LEFT JOIN produtos p ON p.id = i.produto_id "
        f"WHERE i.pedido_id IN ({marcadores}) ORDER BY i.id",
        list(por_id),
    ).fetchall()
    for it in itens:
        por_id[it["pedido_id"]]["itens"].append(
            {
                "produto_id": it["produto_id"],
                "produto_nome": it["produto_nome"] if it["produto_nome"] is not None else "Desconhecido",
                "quantidade": it["quantidade"],
                "preco_unitario": it["preco_unitario"],
            }
        )
    return pedidos


def listar_todos(db):
    return _montar(db, db.execute("SELECT * FROM pedidos").fetchall())


def listar_por_usuario(db, usuario_id):
    return _montar(db, db.execute("SELECT * FROM pedidos WHERE usuario_id = ?", (usuario_id,)).fetchall())


def atualizar_status(db, pedido_id, status):
    with db:
        db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, pedido_id))


def resumo_vendas(db):
    row = db.execute(
        "SELECT COUNT(*) AS total_pedidos, COALESCE(SUM(total), 0) AS faturamento, "
        "COALESCE(SUM(CASE WHEN status = 'pendente' THEN 1 ELSE 0 END), 0) AS pendentes, "
        "COALESCE(SUM(CASE WHEN status = 'aprovado' THEN 1 ELSE 0 END), 0) AS aprovados, "
        "COALESCE(SUM(CASE WHEN status = 'cancelado' THEN 1 ELSE 0 END), 0) AS cancelados "
        "FROM pedidos"
    ).fetchone()
    return dict(row)


def contar(db):
    return db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
