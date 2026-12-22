import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from resultado_uem import preparo
from resultado_uem.config import CATALOGO, Edicao

PDF = b"%PDF-1.4 conteudo"


def saida_pdftotext(texto):
    return mock.Mock(stdout="", stderr=texto)


class VersaoExtracaoTest(unittest.TestCase):
    def test_estavel_e_muda_com_o_pdftotext(self):
        with mock.patch("subprocess.run", return_value=saida_pdftotext("pdftotext 22.12")):
            a, b = preparo.versao_extracao(), preparo.versao_extracao()
        with mock.patch("subprocess.run", return_value=saida_pdftotext("pdftotext 24.02")):
            c = preparo.versao_extracao()
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)


def fetch_falso(chamadas, falha=False):
    def fetch(url):
        chamadas.append(url)
        if falha:
            raise OSError("fora do ar")
        if url.endswith("listao.html"):
            return b'<a href="LG1.pdf">a</a>'
        return PDF
    return fetch


def silencio():
    return contextlib.ExitStack()


class ColetaFaltantesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dados = Path(self.tmp.name)

    def preparar(self, catalogo, fetch):
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            codigo = preparo.preparar(self.dados, catalogo, fetch,
                                      extrair=lambda *a: 0, versao=lambda: "v1")
        return codigo, err.getvalue()

    def test_cache_vazio_nao_chama_fetch(self):
        chamadas = []
        codigo, err = self.preparar(CATALOGO, fetch_falso(chamadas))
        self.assertEqual((codigo, chamadas), (0, []))
        self.assertIn("sem nenhuma edição", err)

    def test_so_a_edicao_sem_pasta(self):
        for e in CATALOGO:
            e.dir_cache(self.dados / "cache").mkdir(parents=True)
        nova = Edicao("INV", 2027)
        chamadas = []
        self.preparar([*CATALOGO, nova], fetch_falso(chamadas))
        self.assertTrue(chamadas)
        self.assertTrue(all("/INV_2027/" in u for u in chamadas), chamadas)

    def test_falha_de_fetch_vira_aviso(self):
        (self.dados / "cache" / "INV_2023").mkdir(parents=True)
        codigo, err = self.preparar([Edicao("INV", 2023), Edicao("VER", 2026)],
                                    fetch_falso([], falha=True))
        self.assertEqual(codigo, 0)
        self.assertIn("VER_2026", err)


class ReextracaoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dados = Path(self.tmp.name)
        (self.dados / "cache" / "INV_2023").mkdir(parents=True)
        self.cat = [Edicao("INV", 2023)]
        self.chamadas = 0

    def rodar(self, versao, codigo=0):
        def extrair(edicoes, conn, cache):
            self.chamadas += 1
            conn.execute("INSERT INTO edicao (codigo, tipo, ano, titulo) "
                         f"VALUES ('X{self.chamadas}','INV',2023,'x')")
            conn.commit()
            return codigo
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return preparo.preparar(self.dados, self.cat, None, extrair=extrair,
                                    versao=lambda: versao)

    def test_banco_ausente_extrai(self):
        self.assertEqual(self.rodar("v1"), 0)
        self.assertEqual(self.chamadas, 1)
        self.assertTrue((self.dados / "resultado.sqlite").exists())
        self.assertEqual((self.dados / "resultado.versao").read_text().strip(), "v1")
        self.assertFalse((self.dados / "resultado.sqlite.novo").exists())

    def test_versao_igual_nao_extrai(self):
        self.rodar("v1")
        banco = self.dados / "resultado.sqlite"
        os.utime(banco, (1000, 1000))
        self.assertEqual(self.rodar("v1"), 0)
        self.assertEqual(self.chamadas, 1)
        self.assertEqual(banco.stat().st_mtime, 1000)

    def test_versao_diferente_reextrai(self):
        self.rodar("v1")
        self.assertEqual(self.rodar("v2"), 0)
        self.assertEqual(self.chamadas, 2)
        self.assertEqual((self.dados / "resultado.versao").read_text().strip(), "v2")

    def test_erro_mantem_banco_e_versao(self):
        self.rodar("v1")
        banco = self.dados / "resultado.sqlite"
        antes = banco.read_bytes()
        (self.dados / "resultado.sqlite.novo").write_bytes(b"sobra")
        self.assertEqual(self.rodar("v2", codigo=1), 1)
        self.assertEqual(banco.read_bytes(), antes)
        self.assertEqual((self.dados / "resultado.versao").read_text().strip(), "v1")
        self.assertFalse((self.dados / "resultado.sqlite.novo").exists())

    def test_excecao_na_extracao_remove_o_novo(self):
        def extrair(*a):
            raise RuntimeError("boom")
        with self.assertRaises(RuntimeError):
            preparo.preparar(self.dados, self.cat, None, extrair=extrair, versao=lambda: "v1")
        self.assertFalse((self.dados / "resultado.sqlite.novo").exists())
        self.assertFalse((self.dados / "resultado.sqlite").exists())
