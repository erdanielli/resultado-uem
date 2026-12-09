import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from resultado_uem import cli
from resultado_uem.config import CATALOGO, Edicao
from resultado_uem.db import conectar

FIXTURE = Path(__file__).parent / "fixtures" / "listao_inv_2026.html"
PDF = b"%PDF-1.4 conteudo"


def fetch_sem(edicao_fora):
    def fetch(url):
        if f"/{edicao_fora}/" in url:
            raise OSError("fora do ar")
        if url.endswith("listao.html"):
            return b'<a href="LG1.pdf">a</a><a href=LG2.pdf>b</a>'
        return PDF
    return fetch


class ColetaCatalogoTest(unittest.TestCase):
    def test_edicao_indisponivel_nao_impede_as_demais(self):
        err = io.StringIO()
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(err):
            codigo = cli.executar_coleta(CATALOGO, fetch_sem("VER_2024"), Path(d))
            pastas = sorted(p.name for p in Path(d).iterdir())
        self.assertEqual(codigo, 1)
        self.assertIn("VER_2024", err.getvalue())
        self.assertNotIn("VER_2024", pastas)
        self.assertEqual(len(pastas), len(CATALOGO) - 1)

    def test_sem_falhas_sai_com_zero(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.executar_coleta(CATALOGO, fetch_sem("nenhuma"), Path(d)), 0)

    def test_edicao_unica(self):
        parser_args = type("A", (), {"edicao": "VER_2024"})()
        self.assertEqual([e.id for e in cli._edicoes(parser_args)], ["VER_2024"])
        parser_args.edicao = None
        self.assertEqual(len(cli._edicoes(parser_args)), 7)


class ExtracaoCatalogoTest(unittest.TestCase):
    def test_falha_de_uma_edicao_preserva_dados_e_segue(self):
        a, b, c = Edicao("INV", 2023), Edicao("VER", 2023), Edicao("INV", 2024)
        with tempfile.TemporaryDirectory() as d:
            cache = Path(d) / "cache"
            conn = conectar(Path(d) / "t.sqlite")
            conn.execute("INSERT INTO edicao (codigo, tipo, ano, titulo) VALUES ('VER_2023','VER',2023,'x')")
            conn.commit()
            # INV_2023 sem cache, VER_2023 com PDF ilegível, INV_2024 sem cache
            (cache / "VER_2023").mkdir(parents=True)
            (cache / "VER_2023" / "LG1.pdf").write_bytes(PDF)
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                codigo = cli.executar_extracao([a, b, c], conn, cache)
            self.assertEqual(codigo, 1)
            self.assertIn("INV_2023", err.getvalue())
            self.assertIn("coleta", err.getvalue())
            self.assertIn("VER_2023", err.getvalue())
            n = conn.execute("SELECT count(*) FROM edicao WHERE codigo='VER_2023'").fetchone()[0]
            self.assertEqual(n, 1)  # dados anteriores intactos
            conn.close()
