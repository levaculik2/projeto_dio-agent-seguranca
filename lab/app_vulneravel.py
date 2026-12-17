"""Login simples de laboratório.

Uso apenas educacional, em ambiente local, para testar o DIO Agent.
Não use este código em produção.
"""
import sqlite3


def criar_banco():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE usuarios (id INTEGER PRIMARY KEY, nome TEXT, senha TEXT, perfil TEXT)")
    cur.executemany(
        "INSERT INTO usuarios (nome, senha, perfil) VALUES (?, ?, ?)",
        [
            ("admin", "admin123", "administrador"),
            ("maria", "maria2024", "usuario"),
            ("joao", "joao2024", "usuario"),
        ],
    )
    conn.commit()
    return conn


def login(conn, nome, senha):
    cur = conn.cursor()
    consulta = "SELECT id, nome, perfil FROM usuarios WHERE nome = '" + \
        nome + "' AND senha = '" + senha + "'"
    cur.execute(consulta)
    return cur.fetchone()


def main():
    conn = criar_banco()
    print("=== Sistema de Login ===")
    nome = input("Usuário: ")
    senha = input("Senha: ")

    usuario = login(conn, nome, senha)
    if usuario:
        print(f"Bem-vindo, {usuario[1]}! Perfil: {usuario[2]}")
    else:
        print("Usuário ou senha inválidos.")


if __name__ == "__main__":
    main()
