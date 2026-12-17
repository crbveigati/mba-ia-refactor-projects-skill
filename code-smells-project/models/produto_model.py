"""Acesso a dados de produtos (queries parametrizadas)."""
COLUNAS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def to_dict(row):
    return {c: row[c] for c in COLUNAS}


def listar(db):
    return [to_dict(r) for r in db.execute("SELECT * FROM produtos").fetchall()]


def buscar_por_id(db, produto_id):
    row = db.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,)).fetchone()
    return to_dict(row) if row else None


def buscar_por_ids(db, ids):
    if not ids:
        return {}
    marcadores = ",".join("?" * len(ids))
    rows = db.execute(f"SELECT * FROM produtos WHERE id IN ({marcadores})", list(ids)).fetchall()
    return {r["id"]: r for r in rows}


def buscar(db, termo=None, categoria=None, preco_min=None, preco_max=None):
    clausulas, params = ["1=1"], []
    if termo:
        clausulas.append("(nome LIKE ? OR descricao LIKE ?)")
        params += [f"%{termo}%", f"%{termo}%"]
    if categoria:
        clausulas.append("categoria = ?")
        params.append(categoria)
    if preco_min:
        clausulas.append("preco >= ?")
        params.append(preco_min)
    if preco_max:
        clausulas.append("preco <= ?")
        params.append(preco_max)
    sql = "SELECT * FROM produtos WHERE " + " AND ".join(clausulas)
    return [to_dict(r) for r in db.execute(sql, params).fetchall()]


def criar(db, nome, descricao, preco, estoque, categoria):
    with db:
        cur = db.execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
            (nome, descricao, preco, estoque, categoria),
        )
    return cur.lastrowid


def atualizar(db, produto_id, nome, descricao, preco, estoque, categoria):
    with db:
        db.execute(
            "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
            (nome, descricao, preco, estoque, categoria, produto_id),
        )


def deletar(db, produto_id):
    with db:
        db.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))


def baixar_estoque(db, produto_id, quantidade):
    """Baixa condicional: só debita se ainda houver estoque (evita estoque negativo)."""
    cur = db.execute(
        "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
        (quantidade, produto_id, quantidade),
    )
    return cur.rowcount == 1


def contar(db):
    return db.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
