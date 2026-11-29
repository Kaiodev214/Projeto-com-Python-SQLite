import hashlib
import sqlite3


def criar_hash(senha):
    return hashlib.sha256(senha.encode()).hexdigest()


def cadastrar_usuario():
    with sqlite3.connect("loja.db") as conexao:
        cursor = conexao.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            nome TEXT PRIMARY KEY,
            senha TEXT NOT NULL,
            saldo INTEGER NOT NULL DEFAULT 0
        )
        """)

        while True:
            nome = input("Digite o seu nome: ").strip()

            if len(nome) < 4:
                print("O seu nome não pode ter menos que 4 caracteres.")
            elif len(nome) > 50:
                print("O seu nome não pode ter mais que 50 caracteres.")
            elif not nome.replace(" ", "").isalpha():
                print("Seu nome só pode conter letras e espaços.")
            else:
                cursor.execute("SELECT 1 FROM usuarios WHERE nome = ?", (nome,))
                if cursor.fetchone():
                    print("Este nome já está cadastrado.")
                else:
                    break

        while True:
            senha = input("Crie a sua senha: ")
            if len(senha) < 4:
                print("A senha deve ter pelo menos 4 caracteres.")
            else:
                break

        saldo = dinheiro_do_cliente()

        cursor.execute(
            "INSERT INTO usuarios (nome, senha, saldo) VALUES (?, ?, ?)",
            (nome, criar_hash(senha), saldo),
        )
        conexao.commit()

    print(f"Usuario {nome} criado com sucesso!")
    return nome, saldo


def entrar_usuario():
    nome = input("Digite o seu nome: ").strip()
    senha = input("Digite a sua senha: ")

    with sqlite3.connect("loja.db") as conexao:
        cursor = conexao.cursor()
        cursor.execute(
            "SELECT saldo FROM usuarios WHERE nome = ? AND senha = ?",
            (nome, criar_hash(senha)),
        )
        usuario = cursor.fetchone()

    if usuario:
        print(f"Bem-vindo, {nome}!")
        return nome, usuario[0]

    print("Nome ou senha errados!")
    return False


def dinheiro_do_cliente():
    while True:
        dinheiro = input("Digite o seu saldo: ")

        try:

            valor = float(dinheiro.replace(",", "."))

            if valor >= 0:
                valor_centavos = round(valor * 100)
                print(f"Valor válido: R$ {valor_centavos / 100:.2f}")
                break
            else:
                print("O valor não pode ser negativo.")

        except ValueError:

            print("Por favor, digite apenas números válidos.")
    return valor_centavos
