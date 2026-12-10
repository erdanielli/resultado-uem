import sqlite3
import tempfile
import unittest
from pathlib import Path

from resultado_uem.db import VERSAO_ESQUEMA, conectar


class VersaoEsquemaTest(unittest.TestCase):
    def test_banco_antigo_e_recriado_vazio(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = Path(d) / "t.sqlite"
            antigo = sqlite3.connect(caminho)
            antigo.executescript(
                "CREATE TABLE edicao (id INTEGER PRIMARY KEY, codigo TEXT, tipo TEXT,"
                " ano INTEGER, titulo TEXT);"
                "INSERT INTO edicao (codigo, tipo, ano, titulo) VALUES ('INV_2026','INV',2026,'x');"
                "CREATE TABLE curso (id INTEGER PRIMARY KEY);"
                "CREATE TABLE resultado (id INTEGER PRIMARY KEY, opcao INTEGER NOT NULL);")
            antigo.commit()
            antigo.close()
            conn = conectar(caminho)
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], VERSAO_ESQUEMA)
            self.assertEqual(conn.execute("SELECT count(*) FROM edicao").fetchone()[0], 0)
            colunas = {r["name"] for r in conn.execute("PRAGMA table_info(resultado)")}
            self.assertIn("nota_e3", colunas)
            self.assertEqual(conn.execute("SELECT count(*) FROM pas_etapa").fetchone()[0], 0)
            conn.close()

    def test_banco_na_versao_atual_e_preservado(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = Path(d) / "t.sqlite"
            conn = conectar(caminho)
            conn.execute("INSERT INTO edicao (codigo, tipo, ano, titulo) VALUES ('INV_2026','INV',2026,'x')")
            conn.commit()
            conn.close()
            conn = conectar(caminho)
            self.assertEqual(conn.execute("SELECT count(*) FROM edicao").fetchone()[0], 1)
            conn.close()

    def test_opcao_e_cota_aceitam_nulo(self):
        conn = conectar(":memory:")
        conn.execute("INSERT INTO edicao (codigo, tipo, ano, titulo) VALUES ('PAS_2023','PAS',2023,'x')")
        conn.execute("INSERT INTO curso (edicao_id, codigo, nome, turno, campus, arquivo)"
                     " VALUES (1,'021','A','M','Maringá','a.pdf')")
        conn.execute("INSERT INTO resultado (curso_id, inscricao, nome, nome_norm, clas,"
                     " situacao_raw, resultado) VALUES (1,'1','A','A',1,'LISTA DE ESPERA','lista-espera')")
        self.assertIsNone(conn.execute("SELECT opcao FROM resultado").fetchone()[0])
