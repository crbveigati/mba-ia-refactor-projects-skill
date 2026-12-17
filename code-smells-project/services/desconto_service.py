"""Regra de desconto do relatório de vendas (antes embutida no acesso a dados)."""
# (limite de faturamento, percentual de desconto) — avaliadas da maior para a menor
FAIXAS_DESCONTO = ((10000, 0.10), (5000, 0.05), (1000, 0.02))


def calcular_desconto(faturamento):
    for limite, taxa in FAIXAS_DESCONTO:
        if faturamento > limite:
            return faturamento * taxa
    return 0
