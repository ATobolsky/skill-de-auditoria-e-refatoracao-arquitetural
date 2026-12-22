from src.config.settings import Settings
from src.models.database import get_db


def _agrupar_pedidos(rows):
    pedidos = {}
    ordem = []
    for row in rows:
        pedido_id = row["id"]
        if pedido_id not in pedidos:
            pedidos[pedido_id] = {
                "id": row["id"],
                "usuario_id": row["usuario_id"],
                "status": row["status"],
                "total": row["total"],
                "criado_em": row["criado_em"],
                "itens": [],
            }
            ordem.append(pedido_id)
        if row["produto_id"] is not None:
            pedidos[pedido_id]["itens"].append(
                {
                    "produto_id": row["produto_id"],
                    "produto_nome": row["produto_nome"] or "Desconhecido",
                    "quantidade": row["quantidade"],
                    "preco_unitario": row["preco_unitario"],
                }
            )
    return [pedidos[pedido_id] for pedido_id in ordem]


PEDIDOS_JOIN = """
    SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em,
           i.produto_id, i.quantidade, i.preco_unitario, pr.nome AS produto_nome
    FROM pedidos p
    LEFT JOIN itens_pedido i ON i.pedido_id = p.id
    LEFT JOIN produtos pr ON pr.id = i.produto_id
"""


class PedidoModel:
    @staticmethod
    def criar(usuario_id, itens):
        db = get_db()
        cursor = db.cursor()
        try:
            cursor.execute("BEGIN")
            total = 0
            produtos_cache = {}
            for item in itens:
                produto_id = item["produto_id"]
                quantidade = item["quantidade"]
                cursor.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,))
                produto = cursor.fetchone()
                if produto is None:
                    db.rollback()
                    return {"erro": f"Produto {produto_id} não encontrado"}
                if produto["estoque"] < quantidade:
                    db.rollback()
                    return {"erro": f"Estoque insuficiente para {produto['nome']}"}
                produtos_cache[produto_id] = produto
                total += produto["preco"] * quantidade

            cursor.execute(
                "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
                (usuario_id, "pendente", total),
            )
            pedido_id = cursor.lastrowid

            for item in itens:
                produto = produtos_cache[item["produto_id"]]
                cursor.execute(
                    """
                    INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario)
                    VALUES (?, ?, ?, ?)
                    """,
                    (pedido_id, item["produto_id"], item["quantidade"], produto["preco"]),
                )
                cursor.execute(
                    "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                    (item["quantidade"], item["produto_id"]),
                )

            db.commit()
            return {"pedido_id": pedido_id, "total": total}
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def listar_por_usuario(usuario_id):
        cursor = get_db().cursor()
        cursor.execute(
            PEDIDOS_JOIN + " WHERE p.usuario_id = ? ORDER BY p.id, i.id",
            (usuario_id,),
        )
        return _agrupar_pedidos(cursor.fetchall())

    @staticmethod
    def listar_todos():
        cursor = get_db().cursor()
        cursor.execute(PEDIDOS_JOIN + " ORDER BY p.id, i.id")
        return _agrupar_pedidos(cursor.fetchall())

    @staticmethod
    def atualizar_status(pedido_id, novo_status):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "UPDATE pedidos SET status = ? WHERE id = ?",
            (novo_status, pedido_id),
        )
        db.commit()
        return cursor.rowcount > 0

    @staticmethod
    def buscar_por_id(pedido_id):
        cursor = get_db().cursor()
        cursor.execute("SELECT id FROM pedidos WHERE id = ?", (pedido_id,))
        return cursor.fetchone() is not None

    @staticmethod
    def relatorio_vendas():
        cursor = get_db().cursor()
        cursor.execute("SELECT COUNT(*) FROM pedidos")
        total_pedidos = cursor.fetchone()[0]
        cursor.execute("SELECT SUM(total) FROM pedidos")
        faturamento = cursor.fetchone()[0] or 0

        def contar_status(status):
            cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = ?", (status,))
            return cursor.fetchone()[0]

        desconto = 0
        for limite, taxa in Settings.DISCOUNT_TIERS:
            if faturamento > limite:
                desconto = faturamento * taxa
                break

        return {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento - desconto, 2),
            "pedidos_pendentes": contar_status("pendente"),
            "pedidos_aprovados": contar_status("aprovado"),
            "pedidos_cancelados": contar_status("cancelado"),
            "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
        }

    @staticmethod
    def contar():
        cursor = get_db().cursor()
        cursor.execute("SELECT COUNT(*) FROM pedidos")
        return cursor.fetchone()[0]
