import json
import tempfile
import unittest
from pathlib import Path

from resultado_uem.config import INVERNO_2026
from resultado_uem.db import conectar
from resultado_uem.extracao import (
    ExtracaoErro,
    extrair_edicao,
    interpretar_candidato,
    interpretar_curso,
    interpretar_situacao,
    interpretar_texto,
    interpretar_vagas,
)

CACHE = Path(__file__).resolve().parent.parent / "dados" / "cache"
TEM_CACHE = len(list(INVERNO_2026.dir_cache(CACHE).glob("*.pdf"))) == 84

LINHA = "24027-0   ADRIANO CÉSAR ANDREOLLA RIBAS      108.3   77.0   185.3      371   L.Espera 3a. Op. (Univ)"
LINHA_EMPATE = "18917-7   OLAVO AUGUSTO JUNQUEIRA FURLANETO   120.6   103.0   223.6   *      52   L.Espera 2a. Op. (Univ)"


class CursoTest(unittest.TestCase):
    def test_simples(self):
        c = interpretar_curso("CURSO: 021 - Administração (Matutino-Maringá)")
        self.assertEqual((c.codigo, c.nome, c.turno, c.campus),
                         ("021", "Administração", "Matutino", "Maringá"))

    def test_turno_composto_e_hifen_no_nome(self):
        c = interpretar_curso(
            "CURSO: 236 - Física - Bacharelado em Física Médica (Vespertino e Noturno-Goioerê)")
        self.assertEqual(c.nome, "Física - Bacharelado em Física Médica")
        self.assertEqual(c.turno, "Vespertino e Noturno")
        self.assertEqual(c.campus, "Goioerê")

    def test_campus_com_espaco(self):
        c = interpretar_curso("CURSO: 591 - Engenharia Agrícola (Integral-Cidade Gaúcha)")
        self.assertEqual(c.campus, "Cidade Gaúcha")

    def test_vagas(self):
        total, cotas = interpretar_vagas(
            "VAGAS: 24 (UNIV.: 17 - CT.SOC.: 3 - CT.SOC.NEG.: 2 - CT.NEG.: 1 - CT.PcD: 1)")
        self.assertEqual(total, 24)
        self.assertEqual(cotas, {"universal": 17, "social": 3, "social-negros": 2,
                                 "negros": 1, "pcd": 1})


class CandidatoTest(unittest.TestCase):
    def test_sem_empate(self):
        c = interpretar_candidato(LINHA)
        self.assertFalse(c.empate)
        self.assertEqual((c.inscricao, c.clas, c.final), ("24027-0", 371, 185.3))
        self.assertEqual(c.situacao.raw, "L.Espera 3a. Op. (Univ)")

    def test_empate(self):
        c = interpretar_candidato(LINHA_EMPATE)
        self.assertTrue(c.empate)
        self.assertEqual(c.clas, 52)
        self.assertEqual(c.nome, "OLAVO AUGUSTO JUNQUEIRA FURLANETO")
        self.assertNotIn("*", c.situacao.raw)
        self.assertEqual(c.situacao.opcao, 2)

    def test_empate_colado_ao_escore(self):
        c = interpretar_candidato(
            "11111-1   FULANO DE TAL   154.8   111.0   265.8*      7   L.Espera 1a. Op. (Univ)")
        self.assertEqual(c.final, 265.8)
        self.assertTrue(c.empate)
        self.assertEqual(c.clas, 7)
        self.assertEqual(c.situacao.raw, "L.Espera 1a. Op. (Univ)")

    def test_ausente(self):
        c = interpretar_candidato("10000-1   FULANO DE TAL   AUS   AUS   AUS   9   L.Espera 1a. Op. (Univ)")
        self.assertTrue(c.ausente)
        self.assertIsNone(c.objetivas)
        self.assertIsNone(c.final)


class SituacaoTest(unittest.TestCase):
    def _verifica(self, raw, resultado, opcao, cota, origem=None):
        s = interpretar_situacao(raw)
        self.assertEqual((s.resultado, s.opcao, s.cota, s.cota_origem),
                         (resultado, opcao, cota, origem))
        self.assertEqual(s.raw, raw)

    def test_quatro_casos(self):
        self._verifica("Ap.Univ-1", "aprovado", 1, "universal")
        self._verifica("Ct.Soc.Neg-2", "aprovado", 2, "social-negros")
        self._verifica("L.Espera 3a. Op. (Ct.PcD)", "lista-espera", 3, "pcd")
        self._verifica("Ap.Univ-1**<-Ct.PcD", "aprovado", 1, "universal", "pcd")

    def test_aproveitamento_da_propria_universal(self):
        self._verifica("Ap.Univ-3**<-Ap.Univ", "aprovado", 3, "universal", "universal")

    def test_origem_desconhecida_continua_erro(self):
        for raw in ("Ap.Univ-1**<-Ct.Xyz", "Ap.Univ-1**<-Ap.Outra", "Ap.Univ-1**<-Univ"):
            with self.assertRaises(ExtracaoErro, msg=raw):
                interpretar_situacao(raw)

    def test_desconhecida(self):
        with self.assertRaises(ExtracaoErro) as ctx:
            interpretar_situacao("Desclassificado")
        self.assertIn("Desclassificado", str(ctx.exception))


TEXTO = f"""CURSO: 021 - Administração (Matutino-Maringá)
VAGAS: 24 (UNIV.: 17 - CT.SOC.: 3 - CT.SOC.NEG.: 2 - CT.NEG.: 1 - CT.PcD: 1)
INSCR.     NOME DO CANDIDATO   OBJETIVAS REDAÇÃO FINAL CLAS SITUAÇÃO
{LINHA}
\f                  1
CURSO: 021 - Administração (Matutino-Maringá)
INSCR.     NOME DO CANDIDATO
{LINHA_EMPATE}
"""


class TextoTest(unittest.TestCase):
    def test_cabecalho_repetido_nao_gera_candidatos(self):
        lista = interpretar_texto(TEXTO, "LG1.pdf")
        self.assertEqual(len(lista.candidatos), 2)
        self.assertEqual(lista.curso.vagas_total, 24)

    def test_linha_corrompida_levanta_erro_com_arquivo_e_pagina(self):
        ruim = TEXTO.replace("185.3", "18x.3")
        with self.assertRaises(ExtracaoErro) as ctx:
            interpretar_texto(ruim, "LG1.pdf")
        msg = str(ctx.exception)
        self.assertIn("LG1.pdf", msg)
        self.assertIn("página 1", msg)
        self.assertIn("24027-0", msg)

    def test_erro_em_pagina_posterior(self):
        ruim = TEXTO.replace("223.6", "22?.6")
        with self.assertRaises(ExtracaoErro) as ctx:
            interpretar_texto(ruim, "LG1.pdf")
        self.assertIn("página 2", str(ctx.exception))


class LinhaRepetidaTest(unittest.TestCase):
    def _texto(self, segunda):
        return TEXTO + "\f\n" + segunda + "\n"

    def test_so_a_classificacao_difere(self):
        lista = interpretar_texto(self._texto(LINHA.replace("371", "372")), "LG1.pdf")
        self.assertEqual([(c.inscricao, c.clas) for c in lista.candidatos],
                         [("24027-0", 371), ("18917-7", 52)])
        (r,) = lista.repetidas
        self.assertEqual((r.arquivo, r.inscricao, r.clas_mantida, r.clas_ignorada),
                         ("LG1.pdf", "24027-0", 371, 372))

    def test_outra_diferenca_e_erro(self):
        outra = LINHA.replace("371", "372")
        for segunda in (outra.replace("185.3", "185.4"),
                        outra.replace("RIBAS", "RIBEIRO"),
                        outra.replace("3a. Op.", "2a. Op.")):
            with self.assertRaises(ExtracaoErro, msg=segunda) as ctx:
                interpretar_texto(self._texto(segunda), "LG1.pdf")
            for trecho in ("LG1.pdf", "página 3", "24027-0"):
                self.assertIn(trecho, str(ctx.exception))


@unittest.skipUnless(TEM_CACHE, "cache do Inverno 2026 ausente (rode a coleta)")
class EdicaoCompletaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.conn = conectar(Path(cls.tmp.name) / "t.sqlite")
        cls.rel = extrair_edicao(INVERNO_2026, cls.conn, CACHE)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.tmp.cleanup()

    def q(self, sql):
        return self.conn.execute(sql).fetchone()[0]

    def test_contagens_do_inverno_2026(self):
        self.assertEqual(self.q("SELECT count(*) FROM resultado"), 25974)
        self.assertEqual(self.q("SELECT count(DISTINCT inscricao) FROM resultado"), 10570)
        self.assertEqual(self.q("SELECT count(DISTINCT nome_norm) FROM resultado"), 10562)
        self.assertEqual(self.q("SELECT count(*) FROM curso"), 84)
        self.assertEqual(self.q("SELECT count(*) FROM resultado WHERE empate"), 23)
        self.assertEqual(self.q("SELECT count(*) FROM resultado WHERE resultado='aprovado'"), 1114)
        self.assertEqual(self.q("SELECT count(*) FROM resultado WHERE resultado='lista-espera'"), 24860)
        self.assertEqual(self.q("SELECT count(*) FROM resultado WHERE cota_origem IS NOT NULL"), 55)
        self.assertEqual(self.q("SELECT count(*) FROM resultado WHERE situacao_raw LIKE '%*%' "
                                "AND situacao_raw NOT LIKE '%**%'"), 0)

    def test_tabelas_consultaveis_e_vagas(self):
        for t in ("edicao", "curso", "resultado"):
            self.conn.execute(f"SELECT * FROM {t} LIMIT 1").fetchall()
        v = self.conn.execute("SELECT vagas_total, vagas_cota FROM curso WHERE codigo='021'").fetchone()
        self.assertEqual(v["vagas_total"], 24)
        self.assertEqual(json.loads(v["vagas_cota"])["universal"], 17)

    def test_repetivel(self):
        extrair_edicao(INVERNO_2026, self.conn, CACHE)  # a 2ª execução (a 1ª foi no setUpClass)
        self.assertEqual(self.q("SELECT count(*) FROM resultado"), 25974)
        self.assertEqual(self.q("SELECT count(*) FROM edicao"), 1)
        self.assertEqual(self.q("SELECT count(*) FROM (SELECT 1 FROM resultado GROUP BY curso_id, inscricao HAVING count(*)>1)"), 0)


class SemCacheTest(unittest.TestCase):
    def test_erro_claro_sem_pdfs(self):
        with tempfile.TemporaryDirectory() as d:
            conn = conectar(Path(d) / "t.sqlite")
            with self.assertRaises(ExtracaoErro):
                extrair_edicao(INVERNO_2026, conn, Path(d) / "cache")

    def test_erro_nao_deixa_registros_parciais(self):
        with tempfile.TemporaryDirectory() as d:
            conn = conectar(Path(d) / "t.sqlite")
            pasta = INVERNO_2026.dir_cache(Path(d) / "cache")
            pasta.mkdir(parents=True)
            (pasta / "ruim.pdf").write_bytes(b"%PDF-1.4 lixo")
            with self.assertRaises(ExtracaoErro):
                extrair_edicao(INVERNO_2026, conn, Path(d) / "cache")
            self.assertEqual(conn.execute("SELECT count(*) FROM edicao").fetchone()[0], 0)
