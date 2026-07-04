"""Camada de rotas (views): liga cada endpoint HTTP ao seu controller. Preserva os paths originais."""

from controllers import health_controller as health
from controllers import pedido_controller as pedido
from controllers import produto_controller as produto
from controllers import usuario_controller as usuario


def register_routes(app):
    add = app.add_url_rule

    add("/", "index", health.index, methods=["GET"])
    add("/health", "health_check", health.health, methods=["GET"])

    add("/produtos", "listar_produtos", produto.listar, methods=["GET"])
    add("/produtos/busca", "buscar_produtos", produto.busca, methods=["GET"])
    add("/produtos/<int:produto_id>", "buscar_produto", produto.buscar, methods=["GET"])
    add("/produtos", "criar_produto", produto.criar, methods=["POST"])
    add(
        "/produtos/<int:produto_id>",
        "atualizar_produto",
        produto.atualizar,
        methods=["PUT"],
    )
    add(
        "/produtos/<int:produto_id>",
        "deletar_produto",
        produto.deletar,
        methods=["DELETE"],
    )

    add("/usuarios", "listar_usuarios", usuario.listar, methods=["GET"])
    add("/usuarios/<int:usuario_id>", "buscar_usuario", usuario.buscar, methods=["GET"])
    add("/usuarios", "criar_usuario", usuario.criar, methods=["POST"])
    add("/login", "login", usuario.login, methods=["POST"])

    add("/pedidos", "criar_pedido", pedido.criar, methods=["POST"])
    add("/pedidos", "listar_todos_pedidos", pedido.listar_todos, methods=["GET"])
    add(
        "/pedidos/usuario/<int:usuario_id>",
        "listar_pedidos_usuario",
        pedido.listar_por_usuario,
        methods=["GET"],
    )
    add(
        "/pedidos/<int:pedido_id>/status",
        "atualizar_status_pedido",
        pedido.atualizar_status,
        methods=["PUT"],
    )

    add(
        "/relatorios/vendas",
        "relatorio_vendas",
        pedido.relatorio_vendas,
        methods=["GET"],
    )
