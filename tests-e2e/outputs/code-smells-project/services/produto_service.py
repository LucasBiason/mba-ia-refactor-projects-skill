"""Regras de negócio de produto: validação na fronteira + orquestração do repositório."""

from config import CATEGORIAS_VALIDAS
from errors import NotFoundError, ValidationError
from models import produto_repository as repo


def listar():
    return repo.listar()


def obter(produto_id):
    produto = repo.buscar_por_id(produto_id)
    if not produto:
        raise NotFoundError("Produto não encontrado")
    return produto


def _validar(dados):
    if not dados:
        raise ValidationError("Dados inválidos")
    for campo in ("nome", "preco", "estoque"):
        if campo not in dados:
            raise ValidationError(f"Campo obrigatório: {campo}")
    nome, preco, estoque = dados["nome"], dados["preco"], dados["estoque"]
    categoria = dados.get("categoria", "geral")
    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if not 2 <= len(nome) <= 200:
        raise ValidationError("Nome deve ter entre 2 e 200 caracteres")
    if categoria not in CATEGORIAS_VALIDAS:
        raise ValidationError(f"Categoria inválida. Válidas: {CATEGORIAS_VALIDAS}")
    return nome, dados.get("descricao", ""), preco, estoque, categoria


def criar(dados):
    nome, descricao, preco, estoque, categoria = _validar(dados)
    return repo.criar(nome, descricao, preco, estoque, categoria)


def atualizar(produto_id, dados):
    obter(produto_id)
    nome, descricao, preco, estoque, categoria = _validar(dados)
    repo.atualizar(produto_id, nome, descricao, preco, estoque, categoria)


def deletar(produto_id):
    obter(produto_id)
    repo.deletar(produto_id)


def buscar(termo, categoria, preco_min, preco_max):
    def _num(valor):
        if valor in (None, ""):
            return None
        try:
            return float(valor)
        except (TypeError, ValueError):
            raise ValidationError("preco_min/preco_max devem ser numéricos")

    return repo.buscar(
        termo or None, categoria or None, _num(preco_min), _num(preco_max)
    )
