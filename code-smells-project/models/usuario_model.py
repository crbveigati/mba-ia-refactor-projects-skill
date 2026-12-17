"""Acesso a dados de usuários. A senha (hash) nunca é serializada."""
from werkzeug.security import check_password_hash, generate_password_hash

COLUNAS_PUBLICAS = ("id", "nome", "email", "tipo", "criado_em")


def to_dict(row):
    return {c: row[c] for c in COLUNAS_PUBLICAS}


def listar(db):
    return [to_dict(r) for r in db.execute("SELECT * FROM usuarios").fetchall()]


def buscar_por_id(db, usuario_id):
    row = db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    return to_dict(row) if row else None


def autenticar(db, email, senha):
    row = db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    if row and row["senha"] and check_password_hash(row["senha"], senha):
        return {"id": row["id"], "nome": row["nome"], "email": row["email"], "tipo": row["tipo"]}
    return None


def criar(db, nome, email, senha, tipo):
    with db:
        cur = db.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, generate_password_hash(senha), tipo),
        )
    return cur.lastrowid


def contar(db):
    return db.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
