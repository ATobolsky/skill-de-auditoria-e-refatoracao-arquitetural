from src.controllers.pedido_controller import PedidoController
from src.controllers.produto_controller import ProdutoController
from src.controllers.sistema_controller import SistemaController
from src.controllers.usuario_controller import UsuarioController


def register_routes(app):
    app.add_url_rule("/", "index", SistemaController.index, methods=["GET"])
    app.add_url_rule("/health", "health_check", SistemaController.health, methods=["GET"])

    app.add_url_rule("/produtos", "listar_produtos", ProdutoController.listar, methods=["GET"])
    app.add_url_rule("/produtos/busca", "buscar_produtos", ProdutoController.buscar, methods=["GET"])
    app.add_url_rule("/produtos/<int:id>", "buscar_produto", ProdutoController.buscar_por_id, methods=["GET"])
    app.add_url_rule("/produtos", "criar_produto", ProdutoController.criar, methods=["POST"])
    app.add_url_rule("/produtos/<int:id>", "atualizar_produto", ProdutoController.atualizar, methods=["PUT"])
    app.add_url_rule("/produtos/<int:id>", "deletar_produto", ProdutoController.deletar, methods=["DELETE"])

    app.add_url_rule("/usuarios", "listar_usuarios", UsuarioController.listar, methods=["GET"])
    app.add_url_rule("/usuarios/<int:id>", "buscar_usuario", UsuarioController.buscar_por_id, methods=["GET"])
    app.add_url_rule("/usuarios", "criar_usuario", UsuarioController.criar, methods=["POST"])
    app.add_url_rule("/login", "login", UsuarioController.login, methods=["POST"])

    app.add_url_rule("/pedidos", "criar_pedido", PedidoController.criar, methods=["POST"])
    app.add_url_rule("/pedidos", "listar_todos_pedidos", PedidoController.listar_todos, methods=["GET"])
    app.add_url_rule(
        "/pedidos/usuario/<int:usuario_id>",
        "listar_pedidos_usuario",
        PedidoController.listar_por_usuario,
        methods=["GET"],
    )
    app.add_url_rule(
        "/pedidos/<int:pedido_id>/status",
        "atualizar_status_pedido",
        PedidoController.atualizar_status,
        methods=["PUT"],
    )
    app.add_url_rule(
        "/relatorios/vendas",
        "relatorio_vendas",
        PedidoController.relatorio_vendas,
        methods=["GET"],
    )
