import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from resultado_uem import cli
from resultado_uem.config import CATALOGO, Edicao
from resultado_uem.db import conectar

FIXTURE = Path(__file__).parent / "fixtures" / "listao_inv_2026.html"
PDF = b"%PDF-1.4 conteudo"


def fetch_sem(edicao_fora):
    def fetch(url):
        if f"/{edicao_fora}/" in url:
            raise OSError("fora do ar")
        if "/PAS_" in url:
            if url.endswith("/"):
                return b"<a href=LG1051000.pdf>1</a><a href=LG2051000.pdf>2</a><a href=etapa3_index.html>3</a>"
            if url.endswith("etapa3_index.html"):
                return b"<a href=listaoD.html>d</a><a href=listao.html>a</a>"
            if url.endswith("listao.html"):
                return b"<a href=LG051021.pdf>a</a>"
            return PDF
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

    def test_pas_indisponivel_nao_impede_as_demais(self):
        err = io.StringIO()
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(err):
            codigo = cli.executar_coleta(CATALOGO, fetch_sem("PAS_2024"), Path(d))
            pastas = sorted(p.name for p in Path(d).iterdir())
            etapas = sorted(p.name for p in (Path(d) / "PAS_2025").iterdir())
        self.assertEqual(codigo, 1)
        self.assertIn("PAS_2024", err.getvalue())
        self.assertNotIn("PAS_2024", pastas)
        self.assertIn("PAS_2025", pastas)
        self.assertEqual(etapas, ["etapa1", "etapa2", "etapa3"])

    def test_sem_falhas_sai_com_zero(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.executar_coleta(CATALOGO, fetch_sem("nenhuma"), Path(d)), 0)

    def test_edicao_unica(self):
        parser_args = type("A", (), {"edicao": "VER_2024"})()
        self.assertEqual([e.id for e in cli._edicoes(parser_args)], ["VER_2024"])
        parser_args.edicao = None
        self.assertEqual(len(cli._edicoes(parser_args)), 12)
        parser_args.edicao = "PAS_2025"
        self.assertEqual([e.id for e in cli._edicoes(parser_args)], ["PAS_2025"])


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


def _lista(*linhas):
    return "\n".join(["CURSO: 656 - Engenharia Ambiental (Integral-Umuarama)", *linhas, ""])


class LinhaRepetidaTest(unittest.TestCase):
    LINHA = "12345-6   FULANO DE TAL   100.0   80.0   180.0   10   L.Espera 1a. Op. (Univ)"

    def _extrair(self, segundas):
        """Uma edição por item de ``segundas``, cada uma com a linha e a sua segunda."""
        edicoes = [Edicao("INV", 2023 + i) for i in range(len(segundas))]
        textos = {f"{e.id}.pdf": _lista(self.LINHA, s) for e, s in zip(edicoes, segundas)}
        out, err = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as d:
            for e in edicoes:
                e.dir_cache(Path(d)).mkdir()
                (e.dir_cache(Path(d)) / f"{e.id}.pdf").write_bytes(PDF)
            conn = conectar(":memory:")
            with mock.patch("resultado_uem.extracao.texto_do_pdf", lambda p: textos[p.name]), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                codigo = cli.executar_extracao(edicoes, conn, Path(d))
            gravadas = [r["codigo"] for r in conn.execute("SELECT codigo FROM edicao ORDER BY ano")]
            conn.close()
        return codigo, out.getvalue(), err.getvalue(), gravadas

    def test_repeticao_igual_e_relatada_sem_nome_e_sai_com_zero(self):
        codigo, out, err, _ = self._extrair([self.LINHA.replace("   10   ", "   11   ")])
        self.assertEqual(codigo, 0)
        self.assertIn("  linha repetida ignorada: INV_2023.pdf, inscrição 12345-6 "
                      "(mantida a classificação 10, ignorada a 11)\n", out)
        self.assertNotIn("FULANO", out + err)

    def test_repeticao_divergente_nao_impede_as_demais(self):
        divergente = self.LINHA.replace("180.0", "181.0")
        codigo, _, err, gravadas = self._extrair([divergente, self.LINHA])
        self.assertEqual(codigo, 1)
        self.assertIn("INV_2023", err)
        self.assertIn("12345-6", err)
        self.assertEqual(gravadas, ["INV_2024"])


class ServirHostTest(unittest.TestCase):
    def _servir(self, *args):
        chamadas = []

        class Falso:
            def serve_forever(self):
                raise KeyboardInterrupt

            def server_close(self):
                pass

        def criar(banco, porta, host="127.0.0.1"):
            chamadas.append((porta, host))
            return Falso()

        saida = io.StringIO()
        with mock.patch("resultado_uem.servidor.criar_servidor", criar), \
                mock.patch("resultado_uem.cli.checar_ambiente"), \
                contextlib.redirect_stdout(saida), contextlib.redirect_stderr(io.StringIO()):
            cli.main(["servir", *args])
        return chamadas[0], saida.getvalue()

    def test_padrao_loopback(self):
        (porta, host), msg = self._servir()
        self.assertEqual((porta, host), (8000, "127.0.0.1"))
        self.assertIn("http://127.0.0.1:8000/", msg)
        self.assertIn("somente nesta máquina", msg)

    def test_ip_especifico(self):
        (_, host), msg = self._servir("--host", "192.168.1.250")
        self.assertEqual(host, "192.168.1.250")
        self.assertIn("http://192.168.1.250:8000/", msg)
        self.assertIn("rede local", msg)
        self.assertNotIn("somente nesta máquina", msg)

    def test_todas_as_interfaces(self):
        (_, host), msg = self._servir("--host", "0.0.0.0", "--porta", "9000")
        self.assertEqual(host, "0.0.0.0")
        self.assertIn("porta 9000", msg)
        self.assertIn("todas as interfaces", msg)


class PrepararCodigoTest(unittest.TestCase):
    def _rodar(self, retorno):
        with mock.patch("resultado_uem.preparo.preparar", return_value=retorno), \
                mock.patch("resultado_uem.cli.checar_ambiente"):
            return cli.main(["preparar"])

    def test_codigos_de_saida(self):
        self.assertEqual(self._rodar(0), 0)
        self.assertEqual(self._rodar(1), 1)

    def test_nao_aceita_edicao(self):
        with mock.patch("resultado_uem.cli.checar_ambiente"), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cli.main(["preparar", "--edicao", "VER_2024"])
