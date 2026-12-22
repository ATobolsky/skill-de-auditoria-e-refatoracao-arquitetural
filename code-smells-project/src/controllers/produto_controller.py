from flask import jsonify, request

from src.config.settings import Settings
from src.models.produto_model import ProdutoModel


class ProdutoController:
    @staticmethod
    def listar():
        produtos = ProdutoModel.listar()
        return jsonify({"dados": produtos, "sucesso": True}), 200

    @staticmethod
    def buscar_por_id(id):
        produto = ProdutoModel.buscar_por_id(id)
        if produto:
            return jsonify({"dados": produto, "sucesso": True}), 200
        return jsonify({"erro": "Produto não encontrado", "sucesso": False}), 404

    @staticmethod
    def _validar_payload(dados, exigir_nome=True):
        if not dados:
            return "Dados inválidos"
        if exigir_nome and "nome" not in dados:
            return "Nome é obrigatório"
        if "preco" not in dados:
            return "Preço é obrigatório"
        if "estoque" not in dados:
            return "Estoque é obrigatório"
        nome = dados.get("nome", "")
        if nome and len(nome) < Settings.NOME_MIN:
            return "Nome muito curto"
        if nome and len(nome) > Settings.NOME_MAX:
            return "Nome muito longo"
        if dados["preco"] < 0:
            return "Preço não pode ser negativo"
        if dados["estoque"] < 0:
            return "Estoque não pode ser negativo"
        categoria = dados.get("categoria", "geral")
        if categoria not in Settings.CATEGORIAS_VALIDAS:
            return "Categoria inválida. Válidas: " + str(list(Settings.CATEGORIAS_VALIDAS))
        return None

    @staticmethod
    def criar():
        dados = request.get_json(silent=True)
        erro = ProdutoController._validar_payload(dados)
        if erro:
            return jsonify({"erro": erro}), 400
        produto_id = ProdutoModel.criar(
            dados["nome"],
            dados.get("descricao", ""),
            dados["preco"],
            dados["estoque"],
            dados.get("categoria", "geral"),
        )
        return jsonify(
            {"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}
        ), 201

    @staticmethod
    def atualizar(id):
        if not ProdutoModel.buscar_por_id(id):
            return jsonify({"erro": "Produto não encontrado"}), 404
        dados = request.get_json(silent=True)
        erro = ProdutoController._validar_payload(dados)
        if erro:
            return jsonify({"erro": erro}), 400
        ProdutoModel.atualizar(
            id,
            dados["nome"],
            dados.get("descricao", ""),
            dados["preco"],
            dados["estoque"],
            dados.get("categoria", "geral"),
        )
        return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200

    @staticmethod
    def deletar(id):
        if not ProdutoModel.buscar_por_id(id):
            return jsonify({"erro": "Produto não encontrado"}), 404
        ProdutoModel.deletar(id)
        return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200

    @staticmethod
    def buscar():
        termo = request.args.get("q", "")
        categoria = request.args.get("categoria", None)
        preco_min = request.args.get("preco_min", None)
        preco_max = request.args.get("preco_max", None)
        if preco_min:
            preco_min = float(preco_min)
        if preco_max:
            preco_max = float(preco_max)
        resultados = ProdutoModel.buscar(termo, categoria, preco_min, preco_max)
        return jsonify(
            {"dados": resultados, "total": len(resultados), "sucesso": True}
        ), 200
