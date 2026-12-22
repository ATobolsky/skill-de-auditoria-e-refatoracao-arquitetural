from flask import jsonify, request

from src.models.usuario_model import UsuarioModel


class UsuarioController:
    @staticmethod
    def listar():
        return jsonify({"dados": UsuarioModel.listar(), "sucesso": True}), 200

    @staticmethod
    def buscar_por_id(id):
        usuario = UsuarioModel.buscar_por_id(id)
        if usuario:
            return jsonify({"dados": usuario, "sucesso": True}), 200
        return jsonify({"erro": "Usuário não encontrado"}), 404

    @staticmethod
    def criar():
        dados = request.get_json(silent=True)
        if not dados:
            return jsonify({"erro": "Dados inválidos"}), 400
        nome = dados.get("nome", "")
        email = dados.get("email", "")
        senha = dados.get("senha", "")
        if not nome or not email or not senha:
            return jsonify({"erro": "Nome, email e senha são obrigatórios"}), 400
        usuario_id = UsuarioModel.criar(nome, email, senha)
        return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201

    @staticmethod
    def login():
        dados = request.get_json(silent=True) or {}
        email = dados.get("email", "")
        senha = dados.get("senha", "")
        if not email or not senha:
            return jsonify({"erro": "Email e senha são obrigatórios"}), 400
        usuario = UsuarioModel.autenticar(email, senha)
        if usuario:
            return jsonify(
                {"dados": usuario, "sucesso": True, "mensagem": "Login OK"}
            ), 200
        return jsonify({"erro": "Email ou senha inválidos", "sucesso": False}), 401
