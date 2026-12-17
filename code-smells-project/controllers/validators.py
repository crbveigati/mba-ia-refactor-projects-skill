"""Validações reutilizáveis (antes duplicadas entre handlers)."""
from middlewares.error_handler import AppError


def exigir_corpo(dados):
    if not dados or not isinstance(dados, dict):
        raise AppError("Dados inválidos")
    return dados


def numero(valor, mensagem):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise AppError(mensagem)
    return valor
