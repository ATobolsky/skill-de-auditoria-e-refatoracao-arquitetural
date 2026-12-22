from flask import jsonify

from src.config.settings import Settings
from src.models.database import get_db
from src.models.pedido_model import PedidoModel
from src.models.produto_model import ProdutoModel
from src.models.usuario_model import UsuarioModel


class SistemaController:
    @staticmethod
    def index():
        return jsonify(
            {
                "mensagem": "Bem-vindo à API da Loja",
                "versao": Settings.APP_VERSION,
                "endpoints": {
                    "produtos": "/produtos",
                    "usuarios": "/usuarios",
                    "pedidos": "/pedidos",
                    "login": "/login",
                    "relatorios": "/relatorios/vendas",
                    "health": "/health",
                },
            }
        )

    @staticmethod
    def health():
        get_db().cursor().execute("SELECT 1")
        return jsonify(
            {
                "status": "ok",
                "database": "connected",
                "counts": {
                    "produtos": ProdutoModel.contar(),
                    "usuarios": UsuarioModel.contar(),
                    "pedidos": PedidoModel.contar(),
                },
                "versao": Settings.APP_VERSION,
                "ambiente": Settings.ENVIRONMENT,
            }
        ), 200
