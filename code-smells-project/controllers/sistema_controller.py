"""Index, health check e operações administrativas."""
import logging

from middlewares.error_handler import AppError
from models import pedido_model, produto_model, usuario_model

logger = logging.getLogger(__name__)


def index():
    return {
        "mensagem": "Bem-vindo à API da Loja",
        "versao": "1.0.0",
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    }


def health(db, versao, ambiente):
    db.execute("SELECT 1")
    return {
        "status": "ok",
        "database": "connected",
        "counts": {
            "produtos": produto_model.contar(db),
            "usuarios": usuario_model.contar(db),
            "pedidos": pedido_model.contar(db),
        },
        "versao": versao,
        "ambiente": ambiente,
    }


def reset_db(db):
    with db:
        for tabela in ("itens_pedido", "pedidos", "produtos", "usuarios"):
            db.execute(f"DELETE FROM {tabela}")  # nomes fixos, sem entrada do usuário
    logger.warning("Banco de dados resetado via /admin/reset-db")


def executar_consulta(db, dados):
    dados = dados if isinstance(dados, dict) else {}
    sql = (dados.get("sql") or "").strip()
    if not sql:
        raise AppError("Query não informada")
    if not sql.upper().startswith("SELECT") or ";" in sql.rstrip(";"):
        raise AppError("Apenas uma consulta SELECT é permitida")
    return [dict(r) for r in db.execute(sql).fetchall()]
