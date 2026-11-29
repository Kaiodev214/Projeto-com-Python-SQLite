import sqlite3


def inicializar_banco():
    with sqlite3.connect("loja.db") as conexao:
        cursor = conexao.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            numero INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            preco REAL NOT NULL,
            estoque INTEGER NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL,
            produto TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            total INTEGER NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            nome TEXT PRIMARY KEY,
            senha TEXT NOT NULL,
            saldo INTEGER NOT NULL DEFAULT 0
        )
        """)

        colunas_usuarios = {
            linha[1]: linha[2]
            for linha in cursor.execute("PRAGMA table_info(usuarios)").fetchall()
        }
        if "saldo" not in colunas_usuarios:
            cursor.execute(
                "ALTER TABLE usuarios ADD COLUMN saldo INTEGER NOT NULL DEFAULT 0"
            )
        elif colunas_usuarios["saldo"] != "INTEGER":
            cursor.execute("ALTER TABLE usuarios RENAME TO usuarios_antiga")
            cursor.execute("""
            CREATE TABLE usuarios (
                nome TEXT PRIMARY KEY,
                senha TEXT NOT NULL,
                saldo INTEGER NOT NULL DEFAULT 0
            )
            """)
            cursor.execute("""
            INSERT INTO usuarios (nome, senha, saldo)
            SELECT nome, senha, CAST(ROUND(COALESCE(saldo, 0) * 100) AS INTEGER)
            FROM usuarios_antiga
            """)
            cursor.execute("DROP TABLE usuarios_antiga")

        colunas_vendas = {
            linha[1]: linha[2]
            for linha in cursor.execute("PRAGMA table_info(vendas)").fetchall()
        }
        if "usuario" not in colunas_vendas or "qtd" in colunas_vendas or colunas_vendas.get("total") != "INTEGER":
            cursor.execute("""
            CREATE TABLE vendas_nova (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT NOT NULL,
                produto TEXT NOT NULL,
                quantidade INTEGER NOT NULL,
                total INTEGER NOT NULL
            )
            """)

            quantidade_antiga = "qtd" if "qtd" in colunas_vendas else "quantidade"
            cursor.execute(f"""
            INSERT INTO vendas_nova (id, usuario, produto, quantidade, total)
            SELECT id, 'desconhecido', produto, {quantidade_antiga},
                   CAST(ROUND(total * 100) AS INTEGER)
            FROM vendas
            """)
            cursor.execute("DROP TABLE vendas")
            cursor.execute("ALTER TABLE vendas_nova RENAME TO vendas")

        cursor.execute("SELECT COUNT(*) FROM produtos")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                "INSERT INTO produtos (numero, nome, preco, estoque) VALUES (?, ?, ?, ?)",
                [
                    (1, "Camiseta", 49.90, 10),
                    (2, "Calça", 129.90, 5),
                    (3, "Boné", 39.90, 20),
                ],
            )

        conexao.commit()

