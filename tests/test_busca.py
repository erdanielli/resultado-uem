import tempfile
import time
import unittest
from pathlib import Path

from rapidfuzz import fuzz

from resultado_uem.busca import Indice, consultar, pontuar
from resultado_uem.config import INVERNO_2026
from resultado_uem.db import conectar
from resultado_uem.extracao import extrair_edicao
from resultado_uem.normaliza import normalizar

NOMES = [
    "ANA BEATRIZ RANGEL GONÇALVES",
    "AARON DE OLIVEIRA DE SOUSA",
    "ADRIANA SANTOS FROTA",
    "RHAYRA ADRIANA OLIVEIRA BALESTRIM",
    "PEDRO HENRIQUE DE SOUZA",
    "MARIA EDUARDA SILVA",
    "JOÃO PAULO BONAN",
]
INDICE = Indice([normalizar(n) for n in NOMES])


def primeiro(consulta):
    r = INDICE.buscar(consulta)
    return r.acertos[0].nome_norm if r.acertos else None


class NormalizacaoTest(unittest.TestCase):
    def test_acentos_caixa_espacos(self):
        self.assertEqual(normalizar("Ana Beatriz Gonçalves"), normalizar("ana  beatriz goncalves "))
        self.assertEqual(normalizar("Ana Beatriz Gonçalves"), "ANA BEATRIZ GONCALVES")

    def test_consulta_sem_acento_acha_nome_acentuado(self):
        self.assertEqual(primeiro("ana beatriz goncalves"), "ANA BEATRIZ RANGEL GONCALVES")
        self.assertEqual(primeiro("joao paulo bonan"), "JOAO PAULO BONAN")

    def test_espacos_irrelevantes(self):
        a = INDICE.buscar("adriana   frota ")
        b = INDICE.buscar("adriana frota")
        self.assertEqual([x.nome_norm for x in a.acertos], [x.nome_norm for x in b.acertos])


class TypoTest(unittest.TestCase):
    def test_tres_erros_de_digitacao(self):
        self.assertEqual(primeiro("ANA BEATRIS RANGEL GONSALVES"), "ANA BEATRIZ RANGEL GONCALVES")
        self.assertEqual(primeiro("aron de oliveira de souza"), "AARON DE OLIVEIRA DE SOUSA")
        self.assertEqual(primeiro("adriana santso frota"), "ADRIANA SANTOS FROTA")

    def test_exato_em_primeiro(self):
        self.assertEqual(primeiro("PEDRO HENRIQUE DE SOUZA"), "PEDRO HENRIQUE DE SOUZA")


class ParcialTest(unittest.TestCase):
    def test_wratio_empata_mas_pontuacao_por_tokens_nao(self):
        a, b = "ADRIANA SANTOS FROTA", "RHAYRA ADRIANA OLIVEIRA BALESTRIM"
        # o WRatio padrão não distingue o acerto do ruído...
        from rapidfuzz.fuzz import WRatio
        self.assertEqual(round(WRatio("adriana frota", a.lower()), 1),
                         round(WRatio("adriana frota", b.lower()), 1))
        # ...a pontuação por tokens sim
        self.assertGreater(pontuar("adriana frota", a), pontuar("adriana frota", b))

    def test_parcial_acha_e_ruido_fica_fora(self):
        r = INDICE.buscar("adriana frota")
        nomes = [x.nome_norm for x in r.acertos]
        self.assertEqual(nomes[0], "ADRIANA SANTOS FROTA")
        self.assertNotIn("RHAYRA ADRIANA OLIVEIRA BALESTRIM", nomes)


class LimiarTest(unittest.TestCase):
    def test_sem_correspondencia_devolve_vazio(self):
        r = INDICE.buscar("xyzqw kkkk")
        self.assertEqual(r.acertos, [])
        self.assertIsNone(r.motivo)

    def test_limite_de_resultados(self):
        indice = Indice([f"MARIA SILVA{n:03d}" for n in range(100)])
        self.assertEqual(len(indice.buscar("maria silva").acertos), 20)

    def test_consulta_vazia(self):
        for c in ("", "   ", "..."):
            r = INDICE.buscar(c)
            self.assertEqual(r.acertos, [])
            self.assertIn("vazia", r.motivo)

    def test_consulta_curta(self):
        r = INDICE.buscar("ab")
        self.assertEqual(r.acertos, [])
        self.assertIn("3", r.motivo)


class FiltroEdicaoTest(unittest.TestCase):
    def test_filtro_antes_do_limite(self):
        # 30 nomes mais próximos só na INV_2023; 30 mais distantes só na VER_2024
        sufixo = [chr(65 + n // 26) + chr(65 + n % 26) for n in range(30)]
        proximos = [(f"MARIA SILVA {x}", "INV_2023") for x in sufixo]
        distantes = [(f"MARIA SILVA SANTOS OLIVEIRA {x}", "VER_2024") for x in sufixo]
        indice = Indice(proximos + distantes)
        sem = indice.buscar("maria silva")
        self.assertEqual(len(sem.acertos), 20)
        self.assertTrue(all(len(a.nome_norm.split()) == 3 for a in sem.acertos))
        com = indice.buscar("maria silva", edicao="VER_2024")
        self.assertEqual(len(com.acertos), 20)
        self.assertTrue(all(len(a.nome_norm.split()) == 5 for a in com.acertos))

    def test_edicao_nao_carregada_e_recusada_com_motivo(self):
        indice = Indice([("MARIA SILVA", "INV_2023")])
        r = indice.buscar("maria silva", edicao="VER_2099")
        self.assertEqual(r.acertos, [])
        self.assertIn("VER_2099", r.motivo)
        self.assertIn("não está disponível", r.motivo)

    def test_nome_em_varias_edicoes_aparece_uma_vez(self):
        indice = Indice([("MARIA SILVA", "INV_2023"), ("MARIA SILVA", "VER_2024")])
        self.assertEqual(len(indice.buscar("maria silva").acertos), 1)
        self.assertEqual(len(indice.buscar("maria silva", edicao="INV_2023").acertos), 1)


def _banco_com(edicoes):
    conn = conectar(":memory:")
    for i, codigo in enumerate(edicoes, start=1):
        tipo, ano = codigo.split("_")
        conn.execute("INSERT INTO edicao (id, codigo, tipo, ano, titulo) VALUES (?,?,?,?,?)",
                     (i, codigo, tipo, int(ano), codigo))
        conn.execute("INSERT INTO curso (id, edicao_id, codigo, nome, turno, campus, arquivo)"
                     " VALUES (?,?,?,?,?,?,?)", (i, i, "1", "Curso", "N", "M", "x"))
        conn.execute(
            "INSERT INTO resultado (curso_id, inscricao, nome, nome_norm, clas, situacao_raw,"
            " resultado, opcao, cota) VALUES (?,?,?,?,?,?,?,?,?)",
            (i, f"0000{i}-0", "Maria Silva", "MARIA SILVA", 1, "L.Espera 1a. Op. (Univ)",
             "lista-espera", 1, "universal"))
    conn.commit()
    return conn


class OrdemEntreEdicoesTest(unittest.TestCase):
    def test_mais_recente_primeiro_e_verao_antes_do_inverno(self):
        # inseridas fora de ordem de propósito
        conn = _banco_com(["INV_2023", "VER_2025", "INV_2025", "VER_2024", "INV_2026"])
        indice = Indice.do_banco(conn)
        r = consultar(conn, indice, "maria silva")
        self.assertEqual([c.edicao for c in r.candidatos],
                         ["INV_2026", "VER_2025", "INV_2025", "VER_2024", "INV_2023"])

    def test_expansao_filtrada_pela_edicao(self):
        conn = _banco_com(["INV_2023", "VER_2024", "INV_2026"])
        indice = Indice.do_banco(conn)
        r = consultar(conn, indice, "maria silva", edicao="VER_2024")
        self.assertEqual([c.edicao for c in r.candidatos], ["VER_2024"])
        r = consultar(conn, indice, "maria silva", edicao="VER_2025")
        self.assertEqual(r.candidatos, [])
        self.assertIn("VER_2025", r.motivo)


CACHE = Path(__file__).resolve().parent.parent / "dados" / "cache"
TEM_CACHE = len(list(INVERNO_2026.dir_cache(CACHE).glob("*.pdf"))) == 84


@unittest.skipUnless(TEM_CACHE, "cache do Inverno 2026 ausente (rode a coleta)")
class EdicaoRealTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.conn = conectar(Path(cls.tmp.name) / "t.sqlite")
        extrair_edicao(INVERNO_2026, cls.conn, CACHE)
        cls.indice = Indice.do_banco(cls.conn)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.tmp.cleanup()

    def test_homonimos_tres_candidatos(self):
        r = consultar(self.conn, self.indice, "PEDRO HENRIQUE DE SOUZA")
        exatos = [c for c in r.candidatos if c.nome == "PEDRO HENRIQUE DE SOUZA"]
        self.assertEqual(len(exatos), 3)
        self.assertEqual(len({c.inscricao for c in exatos}), 3)
        self.assertEqual(r.candidatos[0].nome, "PEDRO HENRIQUE DE SOUZA")

    def test_candidato_agrupa_opcoes_em_ordem(self):
        r = consultar(self.conn, self.indice, "PEDRO HENRIQUE DE SOUZA")
        for c in r.candidatos:
            ops = [o.opcao for o in c.opcoes]
            self.assertEqual(ops, sorted(ops))

    def test_10562_nomes_e_tempo(self):
        self.assertEqual(len(self.indice.nomes), 10562)
        for q in ("pedro henrique de souza", "maria silva", "joao", "xyzqw"):
            t = time.perf_counter()
            self.indice.buscar(q)
            self.assertLess(time.perf_counter() - t, 0.3, q)

    def test_sem_correspondencia_real(self):
        self.assertEqual(self.indice.buscar("qwxzv kjhgf").acertos, [])
