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

    def test_94_listas_do_verao_2026(self):
        f = FetcherFalso(indice=(FIXTURE.parent / "listao_ver_2026.html").read_bytes())
        self.assertEqual(len(descobrir_listas(Edicao("VER", 2026), f)), 94)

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


FIX = Path(__file__).parent / "fixtures"


class FetcherPAS:
    """Serve as páginas gravadas do PAS; qualquer PDF devolve o conteúdo mínimo."""

    def __init__(self, ano, indisponiveis=()):
        listao = "etapa3_listao.html" if ano == 2023 else "listao.html"
        self.paginas = {
            f"/PAS_{ano}/": f"pas_{ano}_index.html",
            f"/PAS_{ano}/etapa3_index.html": f"pas_{ano}_etapa3_index.html",
            f"/PAS_{ano}/{listao}": f"pas_{ano}_{'etapa3_listao' if ano == 2023 else 'listao'}.html",
        }
        if ano >= 2026:
            for n in (1, 2):
                self.paginas[f"/PAS_{ano}/etapa{n}_index.html"] = f"pas_{ano}_etapa{n}_index.html"
        self.substitutas = {}
        self.indisponiveis = set(indisponiveis)
        self.chamadas = []

    def __call__(self, url):
        self.chamadas.append(url)
        if any(url.endswith(i) for i in self.indisponiveis):
            raise OSError("sem rede")
        for sufixo, conteudo in self.substitutas.items():
            if url.endswith(sufixo):
                return conteudo
        for sufixo, arquivo in self.paginas.items():
            if url.endswith(sufixo):
                return (FIX / arquivo).read_bytes()
        if url.endswith(".pdf"):
            return PDF
        raise OSError(f"URL inesperada: {url}")


class DescobertaPASTest(unittest.TestCase):
    def test_pas_2025(self):
        arqs = descobrir_listas(Edicao("PAS", 2025), FetcherPAS(2025))
        self.assertEqual(len(arqs), 1 + 1 + 87)
        self.assertEqual(arqs[0], "etapa1/LG1060000.pdf")
        self.assertEqual(arqs[1], "etapa2/LG2060000.pdf")
        self.assertTrue(all(a.startswith("etapa3/") for a in arqs[2:]))

    def test_pas_2023_listao_em_outro_endereco(self):
        f = FetcherPAS(2023)
        arqs = descobrir_listas(Edicao("PAS", 2023), f)
        self.assertEqual(sum(a.startswith("etapa3/") for a in arqs), 78)
        self.assertTrue(any(u.endswith("/PAS_2023/etapa3_listao.html") for u in f.chamadas))

    def test_pas_2026_etapas_em_paginas_proprias(self):
        arqs = descobrir_listas(Edicao("PAS", 2026), FetcherPAS(2026))
        self.assertEqual(len(arqs), 1 + 1 + 89)
        self.assertEqual(arqs[:2], ["etapa1/LG1064000.pdf", "etapa2/LG2064000.pdf"])
        self.assertTrue(all(a.startswith("etapa3/") for a in arqs[2:]))

    def test_pdfs_no_indice_dispensam_a_pagina_da_etapa(self):
        for ano, etapa3 in ((2023, 78), (2025, 87)):
            f = FetcherPAS(ano)
            arqs = descobrir_listas(Edicao("PAS", ano), f)
            self.assertEqual(len(arqs), 1 + 1 + etapa3, ano)
            self.assertEqual([u for u in f.chamadas if "etapa1_" in u or "etapa2_" in u], [], ano)

    def _falha_na_etapa(self, fetch, etapa, endereco):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ColetaErro) as ctx:
                coletar(Edicao("PAS", 2026), Path(d), fetch)
            self.assertEqual(list(Path(d).iterdir()), [])
        for trecho in ("PAS_2026", f"Etapa {etapa}", endereco):
            self.assertIn(trecho, str(ctx.exception))

    def test_pagina_da_etapa_indisponivel(self):
        for n in (1, 2):
            pagina = f"etapa{n}_index.html"
            self._falha_na_etapa(FetcherPAS(2026, [pagina]), n, f"/PAS_2026/{pagina}")

    def test_pagina_da_etapa_sem_pdf(self):
        for n in (1, 2):
            f = FetcherPAS(2026)
            f.substitutas[f"etapa{n}_index.html"] = b"<a href=index.html>x</a>"
            self._falha_na_etapa(f, n, f"/PAS_2026/etapa{n}_index.html")

    def test_indice_sem_pdf_nem_link(self):
        f = FetcherPAS(2026)
        f.substitutas["/PAS_2026/"] = b"<a href=etapa3_index.html>3</a>"
        self._falha_na_etapa(f, 1, "/PAS_2026/)")

    def test_listao_ordenado_por_classificacao_nao_e_confundido(self):
        from resultado_uem.coleta import _RE_LISTAO
        html = "<a href=listaoD.html>d</a><a href=listao.html>a</a>"
        self.assertEqual(_RE_LISTAO.findall(html), ["listao.html"])

    def test_indice_indisponivel(self):
        with self.assertRaises(ColetaErro) as ctx:
            descobrir_listas(Edicao("PAS", 2025), FetcherPAS(2025, ["/PAS_2025/"]))
        self.assertIn("PAS_2025", str(ctx.exception))
        self.assertIn("/PAS_2025/", str(ctx.exception))

    def test_listao_indisponivel_nao_toca_no_cache(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ColetaErro) as ctx:
                coletar(Edicao("PAS", 2025), Path(d), FetcherPAS(2025, ["listao.html"]))
            self.assertIn("listao.html", str(ctx.exception))
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_coleta_grava_por_etapa(self):
        with tempfile.TemporaryDirectory() as d:
            rel = coletar(Edicao("PAS", 2025), Path(d), FetcherPAS(2025))
            pasta = Path(d) / "PAS_2025"
            self.assertEqual(len(rel.baixadas), 89)
            self.assertEqual(len(list((pasta / "etapa1").glob("*.pdf"))), 1)
            self.assertEqual(len(list((pasta / "etapa2").glob("*.pdf"))), 1)
            self.assertEqual(len(list((pasta / "etapa3").glob("*.pdf"))), 87)
            f2 = FetcherPAS(2025)
            self.assertTrue(coletar(Edicao("PAS", 2025), Path(d), f2).ja_coletada)
