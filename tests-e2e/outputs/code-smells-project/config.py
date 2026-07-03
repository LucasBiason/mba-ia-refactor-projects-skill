"""Configuração central da aplicação. Segredos e ajustes vêm do ambiente (nada hardcoded)."""

import os


class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-nao-use-em-producao")
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
    DB_PATH = os.environ.get("DB_PATH", "loja.db")
    PORT = int(os.environ.get("PORT", "5000"))


# Constantes de domínio (eram magic strings/numbers espalhados)
CATEGORIAS_VALIDAS = [
    "informatica",
    "moveis",
    "vestuario",
    "geral",
    "eletronicos",
    "livros",
]
STATUS_PEDIDO = ["pendente", "aprovado", "enviado", "entregue", "cancelado"]

# Faixas de desconto sobre o faturamento: (limiar, taxa)
FAIXAS_DESCONTO = [(10000, 0.10), (5000, 0.05), (1000, 0.02)]
