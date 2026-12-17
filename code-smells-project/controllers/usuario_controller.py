"""Fluxo dos casos de uso de usuários e login."""
from controllers.validators import exigir_corpo
from middlewares.error_handler import AppError, NotFoundError
from models import usuario_model
from models.constants import TIPO_USUARIO_PADRAO


def listar(db):
    return usuario_model.listar(db)


def buscar(db, usuario_id):
    usuario = usuario_model.buscar_por_id(db, usuario_id)
    if not usuario:
        raise NotFoundError("Usuário não encontrado")
    return usuario


def criar(db, dados):
    dados = exigir_corpo(dados)
    nome, email, senha = dados.get("nome", ""), dados.get("email", ""), dados.get("senha", "")
    if not nome or not email or not senha:
        raise AppError("Nome, email e senha são obrigatórios")
    # O tipo não vem do cliente: impede auto-cadastro como admin.
    return usuario_model.criar(db, nome, email, senha, TIPO_USUARIO_PADRAO)


def login(db, dados):
    dados = dados if isinstance(dados, dict) else {}
    email, senha = dados.get("email", ""), dados.get("senha", "")
    if not email or not senha:
        raise AppError("Email e senha são obrigatórios")
    usuario = usuario_model.autenticar(db, email, senha)
    if not usuario:
        raise AppError("Email ou senha inválidos", 401, {"sucesso": False})
    return usuario
