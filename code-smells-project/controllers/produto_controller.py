"""Fluxo dos casos de uso de produtos."""
from controllers.validators import exigir_corpo, numero
from middlewares.error_handler import AppError, NotFoundError
from models import produto_model
from models.constants import CATEGORIA_PADRAO, CATEGORIAS_VALIDAS, NOME_PRODUTO_MAX, NOME_PRODUTO_MIN


def _validar(dados, validar_nome_categoria):
    dados = exigir_corpo(dados)
    for campo, rotulo in (("nome", "Nome"), ("preco", "Preço"), ("estoque", "Estoque")):
        if campo not in dados:
            raise AppError(f"{rotulo} é obrigatório")
    nome = dados["nome"]
    preco = numero(dados["preco"], "Preço deve ser numérico")
    estoque = numero(dados["estoque"], "Estoque deve ser numérico")
    categoria = dados.get("categoria", CATEGORIA_PADRAO)
    if preco < 0:
        raise AppError("Preço não pode ser negativo")
    if estoque < 0:
        raise AppError("Estoque não pode ser negativo")
    if validar_nome_categoria:
        if not isinstance(nome, str) or len(nome) < NOME_PRODUTO_MIN:
            raise AppError("Nome muito curto")
        if len(nome) > NOME_PRODUTO_MAX:
            raise AppError("Nome muito longo")
        if categoria not in CATEGORIAS_VALIDAS:
            raise AppError("Categoria inválida. Válidas: " + str(list(CATEGORIAS_VALIDAS)))
    return nome, dados.get("descricao", ""), preco, estoque, categoria


def listar(db):
    return produto_model.listar(db)


def buscar(db, produto_id):
    produto = produto_model.buscar_por_id(db, produto_id)
    if not produto:
        raise NotFoundError("Produto não encontrado", {"sucesso": False})
    return produto


def pesquisar(db, termo, categoria, preco_min, preco_max):
    try:
        preco_min = float(preco_min) if preco_min else None
        preco_max = float(preco_max) if preco_max else None
    except ValueError:
        raise AppError("Filtro de preço inválido")
    return produto_model.buscar(db, termo, categoria, preco_min, preco_max)


def criar(db, dados):
    return produto_model.criar(db, *_validar(dados, validar_nome_categoria=True))


def atualizar(db, produto_id, dados):
    if not produto_model.buscar_por_id(db, produto_id):
        raise NotFoundError("Produto não encontrado")
    produto_model.atualizar(db, produto_id, *_validar(dados, validar_nome_categoria=False))


def deletar(db, produto_id):
    if not produto_model.buscar_por_id(db, produto_id):
        raise NotFoundError("Produto não encontrado")
    produto_model.deletar(db, produto_id)
