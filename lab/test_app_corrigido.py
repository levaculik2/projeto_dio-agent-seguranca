"""Testes de regressao do login corrigido.

As payloads abaixo servem apenas para este laboratorio local.
"""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import app_corrigido as app


class TestLoginCorrijido(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = app.criar_banco()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_login_validos(self):
        contas = [
            ("admin", "admin123"),
            ("maria", "maria2024"),
            ("joao", "joao2024"),
        ]
        for usuario, senha in contas:
            with self.subTest(usuario=usuario):
                linha = app.login(self.conn, usuario, senha)
                self.assertIsNotNone(linha)
                self.assertEqual(linha[1], usuario)

    def test_senha_incorreta(self):
        self.assertIsNone(app.login(self.conn, "admin", "senhaerrada"))

    def test_injecao_no_campo_usuario(self):
        payloads = [
            "admin' OR '1'='1' --",
            "admin'--",
            "' OR 1=1 --",
            "admin' OR '1'='1",
            "' OR ''='",
            "admin' OR 1=1 LIMIT 1 --",
        ]
        for payload in payloads:
            with self.subTest(payload=payload):
                self.assertIsNone(app.login(self.conn, payload, "qualquer"))

    def test_injecao_no_campo_senha(self):
        payloads = [
            "' OR '1'='1",
            "x' OR '1'='1' --",
            "' OR 1=1 --",
            "' OR ''='",
        ]
        for payload in payloads:
            with self.subTest(payload=payload):
                self.assertIsNone(app.login(self.conn, "admin", payload))

    def test_campos_vazios(self):
        self.assertIsNone(app.login(self.conn, "", ""))
        self.assertIsNone(app.login(self.conn, "admin", ""))
        self.assertIsNone(app.login(self.conn, "", "admin123"))

    def test_usuario_inexistente(self):
        self.assertIsNone(app.login(self.conn, "usuario_inexistente", "senha"))

    def test_usuario_inexistente_confere_hash_ficticio(self):
        with mock.patch.object(app, "verificar_senha", wraps=app.verificar_senha) as fake:
            self.assertIsNone(app.login(self.conn, "inexistente", "senha"))
        self.assertEqual(fake.call_count, 1)
        self.assertEqual(fake.call_args.args[1].split("$")[1], str(app.ITERACOES))

    def test_hash_guarda_parametros(self):
        h = app.hash_senha("senha123")
        partes = h.split("$")
        self.assertEqual(len(partes), 4)
        self.assertEqual(partes[0], app.ALGORITMO)
        self.assertEqual(int(partes[1]), app.ITERACOES)
        self.assertTrue(app.verificar_senha("senha123", h))
        self.assertFalse(app.verificar_senha("senha456", h))

    def test_hash_tampado_na_iteracao(self):
        h = app.hash_senha("senha123")
        partes = h.split("$")
        tampado = "$".join([partes[0], "1", partes[2], partes[3]])
        self.assertFalse(app.verificar_senha("senha123", tampado))

    def test_controlador_bloqueia_apos_maximo(self):
        c = app.ControladorTentativas(maximo=3, bloqueio_seg=60)
        for _ in range(3):
            c.registrar_falha("admin")
        self.assertTrue(c.bloqueado("admin"))

    def test_controlador_limpa_em_sucesso(self):
        c = app.ControladorTentativas(maximo=3)
        c.registrar_falha("admin")
        c.sucesso("admin")
        self.assertFalse(c.bloqueado("admin"))

    def test_controlador_respeita_janela(self):
        c = app.ControladorTentativas(maximo=3, janela_seg=60, bloqueio_seg=60)
        c.registrar_falha("admin", agora=0)
        c.registrar_falha("admin", agora=10)
        c.registrar_falha("admin", agora=20)
        self.assertTrue(c.bloqueado("admin", agora=21))
        c.registrar_falha("admin", agora=1000)
        self.assertFalse(c.bloqueado("admin", agora=1001))


if __name__ == "__main__":
    unittest.main()