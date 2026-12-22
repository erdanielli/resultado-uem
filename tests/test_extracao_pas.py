import tempfile
import unittest
from pathlib import Path
from unittest import mock

from resultado_uem.config import Edicao
from resultado_uem.db import conectar
from resultado_uem.extracao import ExtracaoErro, extrair_edicao
from resultado_uem.extracao_pas import (
    interpretar_cabecalho_curso,
    interpretar_etapa12,
    interpretar_linha_e12,
    interpretar_linha_e3,
    interpretar_situacao_pas,
    interpretar_texto_e3,
    reconhecer_layout,
)

CACHE = Path(__file__).resolve().parent.parent / "dados" / "cache"

TIT_E12_MAT = "CONH.   LIN.   LIN.     TOTAL"
CAB_E12_MAT = "INSCRIÇÃO   NOME DO CANDIDATO    GERAIS  PORT  ESTR  RED  ETAPA 1  SITUAÇÃO"
TIT_E12_OBJ = "QUESTÕES     TOTAL"
CAB_E12_OBJ = "INSCRIÇÃO   NOME DO CANDIDATO    OBJETIVAS  RED  ETAPA 1  SITUAÇÃO"
TIT_E3_MAT = "CONH. LIN. LIN.    ETAPA 3  ETAPA 2  ETAPA 1"
CAB_E3_MAT = ("INSCRIÇÃO NOME DO CANDIDATO  GERAIS PORT ESTR HIS MAT RED (PESO 2) (PESO 2)"
              " (PESO 1) ESCORE FINAL CLAS SITUAÇÃO")
TIT_E3_OBJ = "QUESTÕES    ETAPA 3  ETAPA 2  ETAPA 1"
CAB_E3_OBJ = ("INSCRIÇÃO NOME DO CANDIDATO  OBJETIVAS RED (PESO 2) (PESO 2) (PESO 1)"
              " ESCORE FINAL CLAS SITUAÇÃO")

L_MAT = " 202322570-3   ABRAÃO LELIS                            37.5    11.0    14.5   108.0     171.0   CLASSIFICADO"
L_OBJ = "202506599-8   ABNER HIRI GUAIUME CAPELARI                    46.0     65.0      111.0   CLASSIFICADO"
L_AUS = "202503720-5   ACSA SIMÔA SILVA                              AUS       AUS         0.0   AUSENTE"
L_LONGO = ("202511191-9   MARIA APARECIDA DE FÁTIMA DOS SANTOS OLIVEIRA SOUZA       89.5     78.0"
           "      167.5   CLASSIFICADO")
E3_MAT = ("202118154-6   ANDREI FELIPE RACHI ZANCANARO       27.0      9.0      16.0     17.4"
          "       5.0     111.0        185.4       170.0       160.0             870.8         10"
          "    APROVADO")
E3_MAT_EMPATE = ("202111241-1   ANNA CLARA FERREIRA       27.0      9.0      16.0     17.4"
                 "       5.0     111.0        185.4       170.0       160.0             870.8  *"
                 "       10    LISTA DE ESPERA")
E3_OBJ = ("202312200-9   ALANA VITÓRIA SANCHES DE MORAIS      84.0     87.0      171.0"
          "        169.5       142.0             823.0         16    L.Espera 1a. Op. (Univ)")


def pagina(titulo, cab_tit, cab, *linhas, ano=2025, etapa=1, com_etapa=True):
    sufixo = f" - ETAPA {etapa}" if com_etapa else ""
    return "\n".join([
        "                  UNIVERSIDADE ESTADUAL DE MARINGÁ    1", "",
        f"                  RESULTADO DO PAS-UEM {ano}{sufixo}", "", cab_tit, cab, *linhas, ""])


class LayoutTest(unittest.TestCase):
    def test_quatro_layouts(self):
        self.assertEqual(reconhecer_layout(TIT_E12_MAT, CAB_E12_MAT)[0].nome, "e12-materia")
        self.assertEqual(reconhecer_layout(TIT_E12_OBJ, CAB_E12_OBJ)[0].nome, "e12-objetivas")
        lay, _ = reconhecer_layout(TIT_E3_MAT, CAB_E3_MAT)
        self.assertEqual((lay.nome, lay.materias[3:]), ("e3-materia", ("his", "mat")))
        self.assertEqual(reconhecer_layout(TIT_E3_OBJ, CAB_E3_OBJ)[0].nome, "e3-objetivas")

    def test_titulo_desconhecido_e_erro(self):
        with self.assertRaises(ExtracaoErro):
            reconhecer_layout(TIT_E12_OBJ, CAB_E12_OBJ.replace("OBJETIVAS", "DISCURSIVAS"))


class LinhaE12Test(unittest.TestCase):
    def test_por_materia(self):
        lay, _ = reconhecer_layout(TIT_E12_MAT, CAB_E12_MAT)
        k = interpretar_linha_e12(L_MAT, lay)
        self.assertEqual((k.inscricao, k.nome), ("202322570-3", "ABRAÃO LELIS"))
        self.assertEqual((k.objetivas, k.redacao, k.total), (63.0, 108.0, 171.0))
        self.assertEqual(k.materias, {"conh_gerais": 37.5, "lin_port": 11.0, "lin_estr": 14.5})
        self.assertFalse(k.ausente)

    def test_por_objetivas_e_nome_longo(self):
        lay, _ = reconhecer_layout(TIT_E12_OBJ, CAB_E12_OBJ)
        k = interpretar_linha_e12(L_OBJ, lay)
        self.assertEqual((k.objetivas, k.redacao, k.total), (46.0, 65.0, 111.0))
        self.assertIsNone(k.materias)
        longo = interpretar_linha_e12(L_LONGO, lay)
        self.assertEqual(longo.nome, "MARIA APARECIDA DE FÁTIMA DOS SANTOS OLIVEIRA SOUZA")

    def test_ausente(self):
        lay, _ = reconhecer_layout(TIT_E12_OBJ, CAB_E12_OBJ)
        k = interpretar_linha_e12(L_AUS, lay)
        self.assertTrue(k.ausente)
        self.assertEqual((k.objetivas, k.redacao, k.total), (None, None, None))

    def test_total_alterado_cita_arquivo_pagina_e_texto(self):
        texto = pagina("", TIT_E12_OBJ, CAB_E12_OBJ, L_OBJ.replace("111.0", "112.0"))
        with self.assertRaises(ExtracaoErro) as ctx:
            interpretar_etapa12(texto, "LG1.pdf", 1, 2025)
        msg = str(ctx.exception)
        self.assertIn("LG1.pdf", msg)
        self.assertIn("página 1", msg)
        self.assertIn("202506599-8", msg)

    def test_texto_completo_e_etapa_do_titulo(self):
        texto = pagina("", TIT_E12_OBJ, CAB_E12_OBJ, L_OBJ, L_AUS)
        self.assertEqual(len(interpretar_etapa12(texto, "a.pdf", 1, 2025)), 2)
        with self.assertRaises(ExtracaoErro):
            interpretar_etapa12(texto, "a.pdf", 2, 2025)  # PDF é da etapa 1
        with self.assertRaises(ExtracaoErro):
            interpretar_etapa12(texto, "a.pdf", 1, 2024)  # edição diferente

    def test_linha_nao_interpretavel(self):
        texto = pagina("", TIT_E12_OBJ, CAB_E12_OBJ, "202506599-8   SEM NOTAS   CLASSIFICADO")
        with self.assertRaises(ExtracaoErro):
            interpretar_etapa12(texto, "a.pdf", 1, 2025)


class LinhaE3Test(unittest.TestCase):
    def test_por_materia(self):
        lay, _ = reconhecer_layout(TIT_E3_MAT, CAB_E3_MAT)
        k = interpretar_linha_e3(E3_MAT, lay)
        self.assertEqual(k.objetivas, 74.4)
        self.assertEqual((k.nota_e3, k.nota_e2, k.nota_e1, k.final), (185.4, 170.0, 160.0, 870.8))
        self.assertEqual(k.materias["his"], 17.4)
        self.assertEqual((k.clas, k.empate), (10, False))
        self.assertEqual((k.situacao.resultado, k.situacao.opcao, k.situacao.cota),
                         ("aprovado", None, "universal"))

    def test_por_objetivas_com_situacao_do_vestibular(self):
        lay, _ = reconhecer_layout(TIT_E3_OBJ, CAB_E3_OBJ)
        k = interpretar_linha_e3(E3_OBJ, lay)
        self.assertEqual((k.objetivas, k.redacao, k.nota_e3, k.final), (84.0, 87.0, 171.0, 823.0))
        self.assertEqual((k.situacao.resultado, k.situacao.opcao), ("lista-espera", 1))

    def test_empate(self):
        lay, _ = reconhecer_layout(TIT_E3_MAT, CAB_E3_MAT)
        k = interpretar_linha_e3(E3_MAT_EMPATE, lay)
        self.assertTrue(k.empate)
        self.assertEqual(k.clas, 10)
        self.assertEqual(k.situacao.resultado, "lista-espera")

    def test_escore_final_divergente(self):
        lay, _ = reconhecer_layout(TIT_E3_MAT, CAB_E3_MAT)
        with self.assertRaises(ExtracaoErro) as ctx:
            interpretar_linha_e3(E3_MAT.replace("870.8", "871.8"), lay)
        self.assertIn("escore final", str(ctx.exception))


class CabecalhoCursoTest(unittest.TestCase):
    def test_vagas_na_linha_do_curso(self):
        c = interpretar_cabecalho_curso(
            "CURSO: 021 - Administração (Matutino-Maringá) (VAGAS: 16)")
        self.assertEqual((c.nome, c.turno, c.campus, c.vagas_total, c.vagas_cota),
                         ("Administração", "Matutino", "Maringá", 16, {}))

    def test_vagas_por_cota_sem_total(self):
        from resultado_uem.extracao import interpretar_vagas
        total, cotas = interpretar_vagas(
            "VAGAS: (UNIV.: 10 - CT.SOC.: 2 - CT.SOC.NEG.: 2 - CT.NEG.: 1 - CT.PcD.: 1)")
        self.assertEqual(total, 16)
        self.assertEqual(cotas, {"universal": 10, "social": 2, "social-negros": 2,
                                 "negros": 1, "pcd": 1})
        with self.assertRaises(ExtracaoErro):
            interpretar_vagas("VAGAS:")


class SituacaoPasTest(unittest.TestCase):
    def test_formas(self):
        s = interpretar_situacao_pas("APROVADO")
        self.assertEqual((s.resultado, s.opcao, s.cota), ("aprovado", None, "universal"))
        s = interpretar_situacao_pas("AP.CT.SOC.NEG")
        self.assertEqual((s.resultado, s.opcao, s.cota), ("aprovado", None, "social-negros"))
        s = interpretar_situacao_pas("LISTA DE ESPERA")
        self.assertEqual((s.resultado, s.opcao, s.cota), ("lista-espera", None, None))
        s = interpretar_situacao_pas("Ct.Soc-2**<-Ct.Neg")
        self.assertEqual((s.resultado, s.opcao, s.cota, s.cota_origem),
                         ("aprovado", 2, "social", "negros"))
        s = interpretar_situacao_pas("Ct.Soc-3**<-Ct.Soc")
        self.assertEqual((s.opcao, s.cota, s.cota_origem), (3, "social", "social"))

    def test_forma_desconhecida(self):
        for raw in ("AP.CT.XYZ", "DESCLASSIFICADO", "aprovado"):
            with self.assertRaises(ExtracaoErro, msg=raw):
                interpretar_situacao_pas(raw)


class ListaE3Test(unittest.TestCase):
    def _texto(self, *linhas, ano=2023):
        return "\n".join([
            f"      RESULTADO DO PAS-UEM {ano} - ETAPA 3",
            "      CURSO: 021 - Administração (Matutino-Maringá) (VAGAS: 16)", "",
            TIT_E3_MAT, CAB_E3_MAT, *linhas, ""])

    def test_lista_com_candidatos(self):
        lista = interpretar_texto_e3(self._texto(E3_MAT), "a.pdf", 2023)
        self.assertEqual(lista.curso.vagas_total, 16)
        self.assertEqual(len(lista.candidatos), 1)

    def test_lista_vazia_e_aceita(self):
        texto = "      RESULTADO DO PAS-UEM 2023 - ETAPA 3\n\n"
        self.assertIsNone(interpretar_texto_e3(texto, "LG3051501.pdf", 2023))

    def test_candidato_sem_cabecalho_e_erro(self):
        texto = "      RESULTADO DO PAS-UEM 2023 - ETAPA 3\n" + TIT_E3_MAT + "\n" + CAB_E3_MAT \
            + "\n" + E3_MAT + "\n"
        with self.assertRaises(ExtracaoErro):
            interpretar_texto_e3(texto, "a.pdf", 2023)

    def test_situacao_desconhecida_cita_arquivo_e_pagina(self):
        with self.assertRaises(ExtracaoErro) as ctx:
            interpretar_texto_e3(self._texto(E3_MAT.replace("APROVADO", "TALVEZ")), "x.pdf", 2023)
        self.assertIn("x.pdf, página 1", str(ctx.exception))


class LinhaRepetidaPasTest(unittest.TestCase):
    def _e3(self, segunda):
        return "\n".join([
            "      RESULTADO DO PAS-UEM 2023 - ETAPA 3",
            "      CURSO: 021 - Administração (Matutino-Maringá) (VAGAS: 16)", "",
            TIT_E3_MAT, CAB_E3_MAT, E3_MAT, segunda, ""])

    def test_etapa3_so_a_classificacao_difere(self):
        segunda = E3_MAT.replace("         10    APROVADO", "         11    APROVADO")
        lista = interpretar_texto_e3(self._e3(segunda), "a.pdf", 2023)
        self.assertEqual([c.clas for c in lista.candidatos], [10])
        (r,) = lista.repetidas
        self.assertEqual((r.inscricao, r.clas_mantida, r.clas_ignorada), ("202118154-6", 10, 11))

    def test_etapa3_outra_diferenca_e_erro(self):
        segunda = E3_MAT.replace("APROVADO", "LISTA DE ESPERA")
        with self.assertRaises(ExtracaoErro) as ctx:
            interpretar_texto_e3(self._e3(segunda), "a.pdf", 2023)
        for trecho in ("a.pdf", "página 1", "202118154-6"):
            self.assertIn(trecho, str(ctx.exception))

    def test_etapas_1_e_2_qualquer_repeticao_e_erro(self):
        for etapa in (1, 2):
            cab = CAB_E12_OBJ.replace("ETAPA 1", f"ETAPA {etapa}")
            texto = pagina("", TIT_E12_OBJ, cab, L_OBJ, L_OBJ, etapa=etapa)
            with self.assertRaises(ExtracaoErro) as ctx:
                interpretar_etapa12(texto, "a.pdf", etapa, 2025)
            for trecho in ("a.pdf", "página 1", "202506599-8"):
                self.assertIn(trecho, str(ctx.exception))


EDICAO = Edicao("PAS", 2025)
E1 = pagina("", TIT_E12_OBJ, CAB_E12_OBJ, L_OBJ, L_AUS, ano=2025, etapa=1)
E2 = pagina("", TIT_E12_OBJ, CAB_E12_OBJ.replace("ETAPA 1", "ETAPA 2"),
            "202506599-8   ABNER HIRI GUAIUME CAPELARI    50.0    50.0    100.0   CLASSIFICADO",
            ano=2025, etapa=2)


def _e3(e2: str, e1: str, final: str) -> str:
    linha = (f"202506599-8   ABNER HIRI GUAIUME CAPELARI      84.0     87.0      171.0"
             f"        {e2}       {e1}             {final}         16    L.Espera 1a. Op. (Univ)")
    return "\n".join([
        "      RESULTADO DO PAS-UEM 2025", "      CURSO: 011 - Economia (Matutino-Maringá)",
        "      VAGAS: (UNIV.: 6)", "", TIT_E3_OBJ, CAB_E3_OBJ, linha, ""])


class ExtracaoPasSinteticaTest(unittest.TestCase):
    """Edição inteira com PDFs falsos: o texto vem de `texto_do_pdf` substituído."""

    def _rodar(self, e3, e1=E1, e2=E2, conn=None):
        with tempfile.TemporaryDirectory() as d:
            base = EDICAO.dir_cache(Path(d))
            for etapa, nome in ((1, "LG1.pdf"), (2, "LG2.pdf"), (3, "LG3.pdf")):
                (base / f"etapa{etapa}").mkdir(parents=True)
                (base / f"etapa{etapa}" / nome).write_bytes(b"%PDF")
            textos = {"LG1.pdf": e1, "LG2.pdf": e2, "LG3.pdf": e3}
            conn = conn or conectar(":memory:")
            with mock.patch("resultado_uem.extracao_pas.texto_do_pdf",
                            lambda p: textos[p.name]):
                return conn, extrair_edicao(EDICAO, conn, Path(d))

    def test_grava_e_reextrai_sem_duplicar(self):
        e3 = _e3("100.0", "111.0", "653.0")
        conn, rel = self._rodar(e3)
        self.assertEqual((rel.etapa1, rel.etapa2, rel.resultados, rel.conferencias), (2, 1, 1, 2))
        self._rodar(e3, conn=conn)
        self.assertEqual(conn.execute("SELECT count(*) FROM pas_etapa").fetchone()[0], 3)
        self.assertEqual(conn.execute("SELECT count(*) FROM resultado").fetchone()[0], 1)
        aus = conn.execute("SELECT count(*) FROM pas_etapa WHERE ausente = 1").fetchone()[0]
        self.assertEqual(aus, 1)
        conn.close()

    def test_linha_repetida_na_etapa3_vai_para_o_relatorio(self):
        e3 = _e3("100.0", "111.0", "653.0")
        linha = e3.strip().splitlines()[-1]
        conn, rel = self._rodar(e3 + linha.replace(" 16    L.", " 17    L.") + "\n")
        self.assertEqual((rel.resultados, [r.clas_ignorada for r in rel.repetidas]), (1, [17]))
        conn.close()

    def test_divergencia_com_a_etapa_anterior_nao_grava_nada(self):
        conn = conectar(":memory:")
        with self.assertRaises(ExtracaoErro) as ctx:
            self._rodar(_e3("99.0", "111.0", "651.0"), conn=conn)  # E2 do PDF é 100.0
        self.assertIn("Etapa 2", str(ctx.exception))
        for tabela in ("edicao", "pas_etapa", "resultado"):
            self.assertEqual(conn.execute(f"SELECT count(*) FROM {tabela}").fetchone()[0], 0)

    def test_falha_numa_etapa_preserva_a_edicao_no_banco(self):
        conn, _ = self._rodar(_e3("100.0", "111.0", "653.0"))
        ruim = E1.replace("111.0", "112.0")
        with self.assertRaises(ExtracaoErro):
            self._rodar(_e3("100.0", "111.0", "653.0"), e1=ruim, conn=conn)
        self.assertEqual(conn.execute("SELECT count(*) FROM pas_etapa").fetchone()[0], 3)
        self.assertEqual(conn.execute("SELECT count(*) FROM resultado").fetchone()[0], 1)
        conn.close()
