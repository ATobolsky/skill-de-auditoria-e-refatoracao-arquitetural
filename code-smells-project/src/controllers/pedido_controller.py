from flask import current_app, jsonify, request

from src.config.settings import Settings
from src.models.pedido_model import PedidoModel


class PedidoController:
    @staticmethod
    def criar():
        dados = request.get_json(silent=True)
        if not dados:
            return jsonify({"erro": "Dados inválidos"}), 400
        usuario_id = dados.get("usuario_id")
        itens = dados.get("itens", [])
        if not usuario_id:
            return jsonify({"erro": "Usuario ID é obrigatório"}), 400
        if not itens:
            return jsonify({"erro": "Pedido deve ter pelo menos 1 item"}), 400
        resultado = PedidoModel.criar(usuario_id, itens)
        if "erro" in resultado:
            return jsonify({"erro": resultado["erro"], "sucesso": False}), 400
        current_app.logger.info(
            "Pedido %s criado para usuario %s", resultado["pedido_id"], usuario_id
        )
        return jsonify(
            {
                "dados": resultado,
                "sucesso": True,
                "mensagem": "Pedido criado com sucesso",
            }
        ), 201

    @staticmethod
    def listar_por_usuario(usuario_id):
        pedidos = PedidoModel.listar_por_usuario(usuario_id)
        return jsonify({"dados": pedidos, "sucesso": True}), 200

    @staticmethod
    def listar_todos():
        return jsonify({"dados": PedidoModel.listar_todos(), "sucesso": True}), 200

    @staticmethod
    def atualizar_status(pedido_id):
        dados = request.get_json(silent=True) or {}
        novo_status = dados.get("status", "")
        if novo_status not in Settings.STATUS_PEDIDO:
            return jsonify({"erro": "Status inválido"}), 400
        PedidoModel.atualizar_status(pedido_id, novo_status)
        return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200

    @staticmethod
    def relatorio_vendas():
        return jsonify({"dados": PedidoModel.relatorio_vendas(), "sucesso": True}), 200
