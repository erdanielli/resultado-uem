import tempfile
import unittest
from pathlib import Path

from resultado_uem.coleta import ColetaErro, coletar, descobrir_listas
from resultado_uem.config import INVERNO_2026, Edicao

FIXTURE = Path(__file__).parent / "fixtures" / "listao_inv_2026.html"
FIXTURE_2025 = Path(__file__).parent / "fixtures" / "listao_inv_2025.html"
PDF = b"%PDF-1.4 conteudo"


class FetcherFalso:
    def __init__(self, ruins=(), indice=...):
        self.chamadas = []
        self.ruins = set(ruins)
        self.indice = FIXTURE.read_bytes() if indice is ... else indice

    def __call__(self, url):
        self.chamadas.append(url)
        if url.endswith("listao.html"):
            if self.indice is None:
                raise OSError("sem rede")
            return self.indice
        nome = url.rsplit("/", 1)[1]
        if nome in self.ruins:
            return b"<html>erro</html>"
        return PDF


class DescobertaTest(unittest.TestCase):
    def test_84_listas(self):
        self.assertEqual(len(descobrir_listas(INVERNO_2026, FetcherFalso())), 84)

    def test_83_listas_sem_aspas_iso(self):
        f = FetcherFalso(indice=FIXTURE_2025.read_bytes())
        self.assertEqual(len(descobrir_listas(Edicao("INV", 2025), f)), 83)

    def test_formas_de_aspas(self):
        for trecho in ('href="LG1.pdf"', "href='LG1.pdf'", "href=LG1.pdf"):
            html = f"<a {trecho}>x</a><a href=http://x.br/index.html>y</a>".encode()
            self.assertEqual(descobrir_listas(INVERNO_2026, FetcherFalso(indice=html)),
                             ["LG1.pdf"], trecho)

    def test_indice_indisponivel(self):
        f = FetcherFalso(indice=None)
        with self.assertRaises(ColetaErro) as ctx:
            descobrir_listas(INVERNO_2026, f)
        self.assertIn("INV_2026", str(ctx.exception))
        self.assertIn("listao.html", str(ctx.exception))


class CacheTest(unittest.TestCase):
    def test_segunda_execucao_sem_requisicao_de_pdf(self):
        with tempfile.TemporaryDirectory() as d:
            f = FetcherFalso()
            r1 = coletar(INVERNO_2026, Path(d), f)
            self.assertEqual(len(r1.baixadas), 84)
            f2 = FetcherFalso()
            r2 = coletar(INVERNO_2026, Path(d), f2)
            self.assertEqual(r2.baixadas, [])
            self.assertTrue(r2.ja_coletada)
            self.assertEqual([u for u in f2.chamadas if u.endswith(".pdf")], [])

    def test_falha_individual_nao_grava_e_nao_impede_demais(self):
        with tempfile.TemporaryDirectory() as d:
            ruim = "LG062021.pdf"
            r = coletar(INVERNO_2026, Path(d), FetcherFalso(ruins=[ruim]))
            self.assertEqual(list(r.falhas), [ruim])
            self.assertEqual(len(r.baixadas), 83)
            cache = INVERNO_2026.dir_cache(Path(d))
            self.assertFalse((cache / ruim).exists())
            self.assertEqual(list(cache.glob("*.part")), [])
            # retomada: só a que falta
            f = FetcherFalso()
            r2 = coletar(INVERNO_2026, Path(d), f)
            self.assertEqual(r2.baixadas, [ruim])

    def test_indice_indisponivel_nao_cria_cache(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ColetaErro):
                coletar(INVERNO_2026, Path(d), FetcherFalso(indice=None))
            self.assertEqual(list(Path(d).iterdir()), [])
