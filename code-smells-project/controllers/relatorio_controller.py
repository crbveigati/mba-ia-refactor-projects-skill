"""Relatório de vendas: dados do model + regra de desconto do service."""
from models import pedido_model
from services.desconto_service import calcular_desconto


def vendas(db):
    r = pedido_model.resumo_vendas(db)
    total_pedidos, faturamento = r["total_pedidos"], r["faturamento"]
    desconto = calcular_desconto(faturamento)
    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": r["pendentes"],
        "pedidos_aprovados": r["aprovados"],
        "pedidos_cancelados": r["cancelados"],
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
    }
