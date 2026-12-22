from werkzeug.security import check_password_hash, generate_password_hash

from src.models.database import get_db


def usuario_publico(row, incluir_tipo=True):
    data = {
        "id": row["id"],
        "nome": row["nome"],
        "email": row["email"],
        "tipo": row["tipo"],
        "criado_em": row["criado_em"],
    }
    if not incluir_tipo:
        data.pop("tipo", None)
        data.pop("criado_em", None)
    return data


class UsuarioModel:
    @staticmethod
    def listar():
        cursor = get_db().cursor()
        cursor.execute("SELECT id, nome, email, tipo, criado_em FROM usuarios")
        return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def buscar_por_id(usuario_id):
        cursor = get_db().cursor()
        cursor.execute(
            "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?",
            (usuario_id,),
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    @staticmethod
    def criar(nome, email, senha, tipo="cliente"):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, generate_password_hash(senha), tipo),
        )
        db.commit()
        return cursor.lastrowid

    @staticmethod
    def autenticar(email, senha):
        cursor = get_db().cursor()
        cursor.execute(
            "SELECT id, nome, email, senha, tipo FROM usuarios WHERE email = ?",
            (email,),
        )
        row = cursor.fetchone()
        if row and check_password_hash(row["senha"], senha):
            return {
                "id": row["id"],
                "nome": row["nome"],
                "email": row["email"],
                "tipo": row["tipo"],
            }
        return None

    @staticmethod
    def contar():
        cursor = get_db().cursor()
        cursor.execute("SELECT COUNT(*) FROM usuarios")
        return cursor.fetchone()[0]
