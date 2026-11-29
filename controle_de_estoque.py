import sqlite3

conexao = sqlite3.connect("loja.db")
cursor = conexao.cursor()

cursor.execute("""
UPDATE produtos
SET estoque = 1000
WHERE numero = 1
""")

cursor.execute("""
UPDATE produtos
SET estoque = 500
WHERE numero = 2
""")

cursor.execute("""
UPDATE produtos
SET estoque = 600
WHERE numero = 3
""")

conexao.commit()

cursor.execute("SELECT numero, nome, estoque FROM produtos ORDER BY numero")
print(cursor.fetchall())

conexao.close()
print("Atualizado com sucesso!")