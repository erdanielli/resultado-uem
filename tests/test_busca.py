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


def _banco(registros):
    """registros: (edicao, inscricao, nome, opcao) com nome_norm normalizado."""
    conn = conectar(":memory:")
    ids = {}
    for edicao, inscricao, nome, opcao in registros:
        if edicao not in ids:
            i = ids[edicao] = len(ids) + 1
            tipo, ano = edicao.split("_")
            conn.execute("INSERT INTO edicao (id, codigo, tipo, ano, titulo) VALUES (?,?,?,?,?)",
                         (i, edicao, tipo, int(ano), edicao))
            conn.execute("INSERT INTO curso (id, edicao_id, codigo, nome, turno, campus, arquivo)"
                         " VALUES (?,?,?,?,?,?,?)", (i, i, "1", "Curso", "N", "M", "x"))
        conn.execute(
            "INSERT INTO resultado (curso_id, inscricao, nome, nome_norm, clas, situacao_raw,"
            " resultado, opcao, cota) VALUES (?,?,?,?,?,?,?,?,?)",
            (ids[edicao], inscricao, nome, normalizar(nome), 1, "L.Espera 1a. Op. (Univ)",
             "lista-espera", opcao, "universal"))
    conn.commit()
    return conn


def _consulta(registros, q):
    conn = _banco(registros)
    return consultar(conn, Indice.do_banco(conn), q)


class OrdemEntreEdicoesTest(unittest.TestCase):
    def test_mais_recente_primeiro_e_verao_antes_do_inverno(self):
        # inseridas fora de ordem de propósito
        r = _consulta([(e, "1-0", "Maria Silva", 1) for e in
                       ["INV_2023", "VER_2025", "INV_2025", "VER_2024", "INV_2026"]], "maria silva")
        self.assertEqual([c.edicao for c in r.candidatos],
                         ["INV_2026", "VER_2025", "INV_2025", "VER_2024", "INV_2023"])

    def test_cenario_inv2026_ver2024_inv2023(self):
        r = _consulta([("INV_2023", "1-0", "Maria Silva", 1), ("INV_2026", "2-0", "Maria Silva", 1),
                       ("VER_2024", "3-0", "Maria Silva", 1)], "maria silva")
        self.assertEqual([c.edicao for c in r.candidatos], ["INV_2026", "VER_2024", "INV_2023"])

    def test_verao_2025_antes_de_inverno_2025(self):
        r = _consulta([("INV_2025", "1-0", "Maria Silva", 1),
                       ("VER_2025", "2-0", "Maria Silva", 1)], "maria silva")
        self.assertEqual([c.edicao for c in r.candidatos], ["VER_2025", "INV_2025"])

    def test_nome_parecido_de_2026_antes_de_identico_de_2023(self):
        r = _consulta([("INV_2023", "1-0", "Maria Silva", 1),
                       ("INV_2026", "2-0", "Maria Silvia", 1)], "maria silva")
        self.assertEqual([(c.edicao, c.nome) for c in r.candidatos],
                         [("INV_2026", "Maria Silvia"), ("INV_2023", "Maria Silva")])

    def test_identico_antes_de_parecido_na_mesma_edicao(self):
        r = _consulta([("INV_2026", "1-0", "Maria Silvia", 1),
                       ("INV_2026", "2-0", "Maria Silva", 1)], "maria silva")
        self.assertEqual([c.nome for c in r.candidatos], ["Maria Silva", "Maria Silvia"])

    def test_proximidade_decide_o_limite_antes_da_edicao(self):
        sufixo = [chr(65 + n // 26) + chr(65 + n % 26) for n in range(30)]
        regs = [("INV_2026", f"{n}-0", f"Maria Silva Santos Oliveira {x}", 1)
                for n, x in enumerate(sufixo)]
        regs.append(("INV_2023", "99-0", "Maria Silva", 1))
        r = _consulta(regs, "maria silva")
        self.assertIn(("INV_2023", "Maria Silva"), [(c.edicao, c.nome) for c in r.candidatos])


def _banco_pas(etapas=(), e3=(), vestibular=()):
    """Banco sintético. etapas: (edição, etapa, inscrição, nome); e3: (edição, inscrição,
    nome, opção, resultado); vestibular: (edição, inscrição, nome)."""
    conn = conectar(":memory:")
    ids: dict[str, int] = {}
    cursos: dict[tuple[str, int], int] = {}

    def edicao(codigo, opcao=1):
        if codigo not in ids:
            i = ids[codigo] = len(ids) + 1
            tipo, ano = codigo.split("_")
            conn.execute("INSERT INTO edicao (id, codigo, tipo, ano, titulo) VALUES (?,?,?,?,?)",
                         (i, codigo, tipo, int(ano), codigo))
        return ids[codigo]

    def curso(codigo, opcao):  # um curso por opção, para que o par (curso, inscrição) seja único
        if (codigo, opcao) not in cursos:
            cursos[(codigo, opcao)] = len(cursos) + 1
            conn.execute("INSERT INTO curso (id, edicao_id, codigo, nome, turno, campus, arquivo)"
                         " VALUES (?,?,?,?,?,?,?)", (cursos[(codigo, opcao)], edicao(codigo),
                                                     str(opcao), f"Curso {opcao}", "Noturno",
                                                     "Maringá", "x"))
        return cursos[(codigo, opcao)]

    for ed, etapa, insc, nome in etapas:
        conn.execute(
            "INSERT INTO pas_etapa (edicao_id, etapa, inscricao, nome, nome_norm, objetivas,"
            " redacao, total, ausente, situacao_raw, arquivo) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (edicao(ed), etapa, insc, nome, normalizar(nome), 10.0, 20.0, 30.0, 0,
             "CLASSIFICADO", "x"))
    for ed, insc, nome, opcao, res in e3:
        conn.execute(
            "INSERT INTO resultado (curso_id, inscricao, nome, nome_norm, clas, situacao_raw,"
            " resultado, opcao, cota, nota_e3, nota_e2, nota_e1) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (curso(ed, opcao or 0), insc, nome, normalizar(nome), 1, "x", res, opcao,
             "universal" if opcao else None, 100.0, 90.0, 80.0))
    for ed, insc, nome in vestibular:
        conn.execute(
            "INSERT INTO resultado (curso_id, inscricao, nome, nome_norm, clas, situacao_raw,"
            " resultado, opcao, cota) VALUES (?,?,?,?,?,?,?,?,?)",
            (curso(ed, 1), insc, nome, normalizar(nome), 1, "x", "lista-espera", 1, "universal"))
    conn.commit()
    return conn


def _busca_pas(q, **dados):
    conn = _banco_pas(**dados)
    return consultar(conn, Indice.do_banco(conn), q).candidatos


class TurmaPasTest(unittest.TestCase):
    def test_turma_com_tres_etapas(self):
        r = _busca_pas(
            "maria silva",
            etapas=[("PAS_2023", 1, "202311111-1", "MARIA SILVA"),
                    ("PAS_2024", 2, "202311111-1", "MARIA SILVA")],
            e3=[("PAS_2025", "202311111-1", "MARIA SILVA", 1, "lista-espera"),
                ("PAS_2025", "202311111-1", "MARIA SILVA", 2, "lista-espera")])
        self.assertEqual(len(r), 1)
        t = r[0]
        self.assertEqual(t.inscricao, "202311111-1")
        self.assertEqual(sorted((e.edicao, e.etapa) for e in t.etapas12),
                         [("PAS_2023", 1), ("PAS_2024", 2)])
        self.assertEqual(len(t.etapas3), 1)
        self.assertEqual([o.opcao for o in t.etapas3[0].opcoes], [1, 2])
        self.assertEqual(t.edicoes, ["PAS_2023", "PAS_2024", "PAS_2025"])

    def test_homonimos_viram_duas_turmas(self):
        r = _busca_pas("maria silva", etapas=[
            ("PAS_2024", 1, "202411111-1", "MARIA SILVA"),
            ("PAS_2024", 1, "202422222-2", "MARIA SILVA")])
        self.assertEqual(sorted(t.inscricao for t in r), ["202411111-1", "202422222-2"])

    def test_sobrenome_acrescentado_encontra_a_turma_inteira(self):
        r = _busca_pas("maria silva de souza", etapas=[
            ("PAS_2024", 1, "202311111-1", "MARIA SILVA"),
            ("PAS_2025", 2, "202311111-1", "MARIA SILVA DE SOUZA")])
        self.assertEqual(len(r), 1)
        self.assertEqual(len(r[0].etapas12), 2)
        self.assertEqual(r[0].nome, "MARIA SILVA DE SOUZA")  # etapa mais recente

    def test_grafia_identica_define_a_proximidade(self):
        r = _busca_pas("maria silva", etapas=[
            ("PAS_2024", 1, "202311111-1", "MARIA SILVA"),
            ("PAS_2025", 2, "202311111-1", "MARIA SILVA DE SOUZA")])
        self.assertEqual(len(r), 1)
        self.assertAlmostEqual(r[0].nota, 100.0)

    def test_pas_e_vestibular_sem_vinculo(self):
        r = _busca_pas(
            "maria silva",
            etapas=[("PAS_2024", 1, "202411111-1", "MARIA SILVA")],
            vestibular=[("INV_2024", "11111-1", "MARIA SILVA")])
        self.assertEqual(len(r), 2)
        self.assertEqual({type(c).__name__ for c in r}, {"Candidato", "TurmaPas"})

    def test_pas_e_vestibular_do_mesmo_ano(self):
        r = _busca_pas(
            "maria silva",
            etapas=[("PAS_2025", 1, "202511111-1", "MARIA SILVA")],
            vestibular=[("VER_2025", "11111-1", "MARIA SILVA")])
        self.assertEqual([type(c).__name__ for c in r], ["TurmaPas", "Candidato"])

    def test_turma_pela_edicao_mais_recente(self):
        r = _busca_pas(
            "maria silva",
            etapas=[("PAS_2023", 1, "202211111-1", "MARIA SILVA"),
                    ("PAS_2024", 2, "202211111-1", "MARIA SILVA")],
            vestibular=[("INV_2025", "11111-1", "MARIA SILVA")])
        self.assertEqual([type(c).__name__ for c in r], ["Candidato", "TurmaPas"])

    def test_pas_so_com_e3_sem_opcao(self):
        r = _busca_pas("maria silva", e3=[("PAS_2023", "202111111-1", "MARIA SILVA", None,
                                           "lista-espera")])
        self.assertEqual(len(r), 1)
        self.assertIsNone(r[0].etapas3[0].opcoes[0].opcao)
        self.assertEqual(r[0].etapas12, [])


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
