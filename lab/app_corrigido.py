"""Login de laboratorio - versao corrigida.

Use apenas em laboratorio local. As contas de exemplo existem para facilitar
os testes e nao devem ser usadas em producao.
"""

import hashlib
import hmac
import getpass
import os
import sqlite3
import time
from collections import deque

ALGORITMO = "pbkdf2_sha256"
ITERACOES = 600_000
TAM_SAL = 16
ITERACOES_MIN = 100_000
ITERACOES_MAX = 10_000_000


def hash_senha(senha, iteracoes=ITERACOES, sal=None):
    """Cria hash com algoritmo, iteracoes, salt e digest.

    O formato guarda os parametros para permitir trocar iteracoes depois
    sem perder a capacidade de verificar senhas antigas.
    """
    if sal is None:
        sal = os.urandom(TAM_SAL)
    digest = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), sal, iteracoes)
    return f"{ALGORITMO}${iteracoes}${sal.hex()}${digest.hex()}"


def verificar_senha(senha, armazenada):
    """Verifica a senha usando os parametros gravados no hash."""
    if not isinstance(senha, str):
        return False
    try:
        algoritmo, iteracoes_txt, sal_hex, digest_hex = armazenada.split("$")
        if algoritmo != ALGORITMO:
            return False
        iteracoes = int(iteracoes_txt)
        if iteracoes < ITERACOES_MIN or iteracoes > ITERACOES_MAX:
            return False
        sal = bytes.fromhex(sal_hex)
    except (ValueError, AttributeError):
        return False
    digest = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), sal, iteracoes)
    return hmac.compare_digest(digest.hex(), digest_hex)


# Hash ficticio: um usuario inexistente deve gastar o mesmo trabalho
# computacional de um usuario real, sem revelar existencia pelo tempo.
HASH_FICTICIO = hash_senha(os.urandom(32).hex())


def criar_banco():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE usuarios (id INTEGER PRIMARY KEY, nome TEXT UNIQUE, "
        "senha TEXT, perfil TEXT)"
    )
    # Contas de exemplo apenas para o laboratorio. Em producao, use cadastro
    # real, sem contas padrao e com senhas definidas pelo proprio usuario.
    usuarios = [
        ("admin", "admin123", "administrador"),
        ("maria", "maria2024", "usuario"),
        ("joao", "joao2024", "usuario"),
    ]
    cur.executemany(
        "INSERT INTO usuarios (nome, senha, perfil) VALUES (?, ?, ?)",
        [(nome, hash_senha(senha), perfil) for nome, senha, perfil in usuarios],
    )
    conn.commit()
    return conn


def login(conn, nome, senha):
    cur = conn.cursor()
    # Consulta preparada: o valor vai separado da consulta, nunca como codigo SQL.
    cur.execute(
        "SELECT id, nome, perfil, senha FROM usuarios WHERE nome = ?",
        (nome,),
    )
    linha = cur.fetchone()
    if linha is None:
        # Faz trabalho equivalente ao de um usuario existente.
        verificar_senha(senha, HASH_FICTICIO)
        return None
    if not verificar_senha(senha, linha[3]):
        return None
    return linha[0], linha[1], linha[2]


class ControladorTentativas:
    """Limite simples em memoria para o laboratorio.

    Em producao, use armazenamento compartilhado (por exemplo Redis) e combine
    a chave com o endereco de origem, para nao deixar um atacante trancar
    contas inteiras sozinho.
    """

    def __init__(self, maximo=5, janela_seg=300, bloqueio_seg=60):
        if maximo < 1:
            raise ValueError("maximo deve ser maior que zero")
        if janela_seg < 0 or bloqueio_seg < 0:
            raise ValueError("janela e bloqueio devem ser maiores ou iguais a zero")
        self.maximo = maximo
        self.janela_seg = janela_seg
        self.bloqueio_seg = bloqueio_seg
        self.falhas = {}
        self.bloqueado_ate = {}

    def _limpar(self, chave, agora):
        fila = self.falhas.get(chave)
        if not fila:
            return
        while fila and agora - fila[0] > self.janela_seg:
            fila.popleft()
        if not fila:
            del self.falhas[chave]

    def bloqueado(self, chave, agora=None):
        agora = time.time() if agora is None else agora
        return agora < self.bloqueado_ate.get(chave, 0)

    def registrar_falha(self, chave, agora=None):
        agora = time.time() if agora is None else agora
        if self.bloqueado(chave, agora):
            return
        self._limpar(chave, agora)
        fila = self.falhas.setdefault(chave, deque())
        fila.append(agora)
        if len(fila) >= self.maximo:
            self.bloqueado_ate[chave] = agora + self.bloqueio_seg

    def sucesso(self, chave):
        self.falhas.pop(chave, None)
        self.bloqueado_ate.pop(chave, None)


def main():
    conn = criar_banco()
    controlador = ControladorTentativas(maximo=5, janela_seg=300, bloqueio_seg=60)
    print("=== Sistema de Login ===")
    while True:
        nome = input("Usuário: ")
        chave = nome.strip().lower()
        if controlador.bloqueado(chave):
            print("Muitas tentativas para este usuário. Aguarde alguns minutos.")
            continue
        senha = getpass.getpass("Senha: ")
        usuario = login(conn, nome, senha)
        if usuario:
            controlador.sucesso(chave)
            print(f"Bem-vindo, {usuario[1]}! Perfil: {usuario[2]}")
            break
        controlador.registrar_falha(chave)
        print("Usuário ou senha inválidos.")


if __name__ == "__main__":
    main()