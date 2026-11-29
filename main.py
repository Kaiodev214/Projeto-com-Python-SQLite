import sqlite3

from Banco import inicializar_banco
from Usuario import cadastrar_usuario, entrar_usuario

inicializar_banco()

print("1 - Cadastrar usuario")
print("2 - Entrar")
escolha = input("Escolha: ")

if escolha == "1":
    usuario = cadastrar_usuario()
elif escolha == "2":
    usuario = entrar_usuario()
    if not usuario:
        raise SystemExit
else:
    print("Opcao invalida!")
    raise SystemExit

nome_usuario, dinheiro = usuario

conexao = sqlite3.connect("loja.db")
cursor = conexao.cursor()

while True:
    print("\n--- Menu ---")
    print("1 - Ver produtos")
    print("2 - Comprar")
    print("3 - Sair")
    opcao = input("Escolha: ")

    if opcao == "1":
        cursor.execute("SELECT numero, nome, preco, estoque FROM produtos ORDER BY numero")
        for numero, nome, preco, estoque in cursor.fetchall():
            print(f"{numero} - {nome} | Preco: R$ {preco:.2f} | Estoque: {estoque}")

    elif opcao == "2":
        try:
            numero_escolhido = int(input("Digite o numero do produto que deseja comprar: "))
            quantidade = int(input("Quantas voce quer: "))
        except ValueError:
            print("Digite apenas numeros inteiros!")
            continue

        cursor.execute(
            "SELECT nome, preco, estoque FROM produtos WHERE numero = ?",
            (numero_escolhido,),
        )
        produto = cursor.fetchone()

        if not produto:
            print("Produto nao existe!")
            continue

        nome_produto, preco_produto, estoque_produto = produto

        if quantidade <= 0 or quantidade > estoque_produto:
            print("Nao tem tanto em estoque!")
            continue

        preco_centavos = round(preco_produto * 100)
        total = preco_centavos * quantidade

        if total > dinheiro:
            print("Saldo insuficiente!")
            continue

        novo_estoque = estoque_produto - quantidade
        dinheiro = dinheiro - total

        cursor.execute(
            "UPDATE produtos SET estoque = ? WHERE numero = ?",
            (novo_estoque, numero_escolhido),
        )
        cursor.execute(
            "INSERT INTO vendas (usuario, produto, quantidade, total) VALUES (?, ?, ?, ?)",
            (nome_usuario, nome_produto, quantidade, total),
        )
        cursor.execute(
            "UPDATE usuarios SET saldo = ? WHERE nome = ?",
            (dinheiro, nome_usuario),
        )
        conexao.commit()
        print("Compra finalizada")
        print(f"Voce comprou {quantidade} x {nome_produto} por R$ {total / 100:.2f}")
        print(f"Seu saldo restante é de R$ {dinheiro / 100:.2f}")

    elif opcao == "3":
        print("Saindo... Valeu!")
        break
    else:
        print("Opcao invalida!")

conexao.close()