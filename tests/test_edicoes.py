"""Contagens de referência de cada edição, medidas sobre os PDFs completos.

Cada edição só é testada se o cache dela está completo (rode a coleta).
"""
import tempfile
import unittest
from pathlib import Path

from resultado_uem.busca import Indice, consultar
from resultado_uem.config import edicao_por_id, ordem_da_edicao
from resultado_uem.db import conectar
from resultado_uem.extracao import extrair_edicao

CACHE = Path(__file__).resolve().parent.parent / "dados" / "cache"

# edição: (listas, registros, inscrições, empates, aprovados, espera, com origem)
ESPERADO = {
    "INV_2023": (80, 27570, 11094, 2, 1130, 26440, 182),
    "VER_2023": (86, 16483, 6860, 0, 1142, 15341, 200),
    "INV_2024": (76, 23376, 9711, 0, 1101, 22275, 103),
    "VER_2024": (89, 17116, 7061, 15, 865, 16251, 67),
    "INV_2025": (83, 21997, 9001, 2, 931, 21066, 95),
    "VER_2025": (90, 19590, 8018, 0, 959, 18631, 51),
    "INV_2026": (84, 25974, 10570, 23, 1114, 24860, 55),
    "VER_2026": (94, 16175, 6792, 0, 1188, 14987, 88),
}


def _completo(codigo: str, listas: int) -> bool:
    return len(list(edicao_por_id(codigo).dir_cache(CACHE).glob("*.pdf"))) == listas


class ContagensPorEdicaoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.conn = conectar(Path(cls.tmp.name) / "t.sqlite")
        cls.carregadas = []
        for codigo, esperado in ESPERADO.items():
            if _completo(codigo, esperado[0]):
                extrair_edicao(edicao_por_id(codigo), cls.conn, CACHE)
                cls.carregadas.append(codigo)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.tmp.cleanup()

    def _consulta(self, codigo, sql):
        return self.conn.execute(
            "SELECT " + sql + " FROM resultado r JOIN curso c ON c.id = r.curso_id"
            " JOIN edicao e ON e.id = c.edicao_id WHERE e.codigo = ?", (codigo,)
        ).fetchone()[0]

    def _verifica(self, codigo):
        if codigo not in self.carregadas:
            self.skipTest(f"cache de {codigo} ausente ou incompleto (rode a coleta)")
        listas, registros, inscricoes, empates, aprovados, espera, origem = ESPERADO[codigo]
        n = self.conn.execute(
            "SELECT count(*) FROM curso c JOIN edicao e ON e.id = c.edicao_id"
            " WHERE e.codigo = ?", (codigo,)).fetchone()[0]
        self.assertEqual(n, listas, "cursos")
        self.assertEqual(self._consulta(codigo, "count(*)"), registros, "registros")
        self.assertEqual(self._consulta(codigo, "count(DISTINCT r.inscricao)"), inscricoes,
                         "inscrições")
        self.assertEqual(self._consulta(codigo, "sum(r.empate)"), empates, "empates")
        self.assertEqual(self._consulta(codigo, "sum(r.resultado = 'aprovado')"), aprovados,
                         "aprovados")
        self.assertEqual(self._consulta(codigo, "sum(r.resultado = 'lista-espera')"), espera,
                         "lista de espera")
        self.assertEqual(self._consulta(codigo, "count(r.cota_origem)"), origem, "cota de origem")
        self.assertEqual(self._consulta(codigo, "sum(replace(r.situacao_raw, '**', '') LIKE '%*%')"), 0,
                         "marcador de empate vazou para a situação")

    def test_inv_2023(self): self._verifica("INV_2023")
    def test_ver_2023(self): self._verifica("VER_2023")
    def test_inv_2024(self): self._verifica("INV_2024")
    def test_ver_2024(self): self._verifica("VER_2024")
    def test_inv_2025(self): self._verifica("INV_2025")
    def test_ver_2025(self): self._verifica("VER_2025")
    def test_inv_2026(self): self._verifica("INV_2026")
    def test_ver_2026(self): self._verifica("VER_2026")

    def test_total_do_vestibular(self):
        if len(self.carregadas) != len(ESPERADO):
            self.skipTest("nem todas as edições estão coletadas")
        total = self.conn.execute("SELECT count(*) FROM resultado").fetchone()[0]
        self.assertEqual(total, 168281)

    def test_busca_sobre_o_vestibular(self):
        if len(self.carregadas) != len(ESPERADO):
            self.skipTest("nem todas as edições estão coletadas")
        import time
        indice = Indice.do_banco(self.conn)
        self.assertEqual(len(indice.nomes), 43126)
        for q in ("pedro henrique de souza", "maria silva", "joao", "xyzqw"):
            t = time.perf_counter()
            indice.buscar(q)
            self.assertLess(time.perf_counter() - t, 0.3, q)

    def test_ordem_por_edicao_sobre_dados_reais(self):
        if len(self.carregadas) != len(ESPERADO):
            self.skipTest("nem todas as edições estão coletadas")
        indice = Indice.do_banco(self.conn)
        todas = consultar(self.conn, indice, "maria silva")
        self.assertGreater(len({c.edicao for c in todas.candidatos}), 1)
        ordens = [ordem_da_edicao(c.edicao) for c in todas.candidatos]
        self.assertEqual(ordens, sorted(ordens, reverse=True))


# PAS: edição -> (listas E3, vazias, cursos, registros E3, inscrições E3, aprovados,
#                 espera, com origem, E1, E2, ausentes E1, ausentes E2)
ESPERADO_PAS = {
    "PAS_2023": (78, 1, 77, 3149, 3149, 613, 2536, 0, 10528, 6946, 0, 0),
    "PAS_2024": (81, 0, 81, 2899, 2899, 347, 2552, 0, 11002, 7725, 0, 0),
    "PAS_2025": (87, 0, 87, 9217, 3721, 730, 8487, 62, 11172, 7970, 1165, 537),
    "PAS_2026": (89, 0, 89, 8255, 3164, 378, 7877, 4, 10287, 6644, 0, 0),
}


def _pas_completo(codigo: str, listas: int) -> bool:
    base = edicao_por_id(codigo).dir_cache(CACHE)
    return (len(list((base / "etapa1").glob("*.pdf"))) == 1
            and len(list((base / "etapa2").glob("*.pdf"))) == 1
            and len(list((base / "etapa3").glob("*.pdf"))) == listas)


class ContagensPASTest(unittest.TestCase):
    """Catálogo inteiro, em ordem cronológica: o PAS confere E1/E2 já gravadas."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.conn = conectar(Path(cls.tmp.name) / "t.sqlite")
        cls.relatorios = {}
        cls.completo = all(
            _completo(c, ESPERADO[c][0]) for c in ESPERADO
        ) and all(_pas_completo(c, ESPERADO_PAS[c][0]) for c in ESPERADO_PAS)
        if cls.completo:
            for edicao in sorted(
                (edicao_por_id(c) for c in (*ESPERADO, *ESPERADO_PAS)), key=lambda e: e.ordem
            ):
                cls.relatorios[edicao.id] = extrair_edicao(edicao, cls.conn, CACHE)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.tmp.cleanup()

    def setUp(self):
        if not self.completo:
            self.skipTest("cache incompleto (rode a coleta das doze edições)")

    def _q(self, sql, *params):
        return self.conn.execute(sql, params).fetchone()[0]

    def _e3(self, codigo, expr):
        return self._q(
            f"SELECT {expr} FROM resultado r JOIN curso c ON c.id = r.curso_id"
            " JOIN edicao e ON e.id = c.edicao_id WHERE e.codigo = ?", codigo)

    def _etapa(self, codigo, etapa, expr="count(*)"):
        return self._q(
            f"SELECT {expr} FROM pas_etapa p JOIN edicao e ON e.id = p.edicao_id"
            " WHERE e.codigo = ? AND p.etapa = ?", codigo, etapa)

    def _verifica(self, codigo):
        (listas, vazias, cursos, registros, inscricoes, aprovados, espera, origem,
         e1, e2, aus1, aus2) = ESPERADO_PAS[codigo]
        rel = self.relatorios[codigo]
        self.assertEqual(len(rel.listas_vazias), vazias)
        self.assertEqual(rel.cursos, cursos)
        self.assertEqual(self._e3(codigo, "count(*)"), registros)
        self.assertEqual(self._e3(codigo, "count(DISTINCT r.inscricao)"), inscricoes)
        self.assertEqual(self._e3(codigo, "sum(r.resultado = 'aprovado')"), aprovados)
        self.assertEqual(self._e3(codigo, "sum(r.resultado = 'lista-espera')"), espera)
        self.assertEqual(self._e3(codigo, "count(r.cota_origem)"), origem)
        self.assertEqual(self._etapa(codigo, 1), e1)
        self.assertEqual(self._etapa(codigo, 2), e2)
        self.assertEqual(self._etapa(codigo, 1, "sum(p.ausente)"), aus1)
        self.assertEqual(self._etapa(codigo, 2, "sum(p.ausente)"), aus2)

    def test_pas_2023(self): self._verifica("PAS_2023")
    def test_pas_2024(self): self._verifica("PAS_2024")
    def test_pas_2025(self): self._verifica("PAS_2025")
    def test_pas_2026(self): self._verifica("PAS_2026")

    def test_linha_repetida_do_verao_2026(self):
        relatadas = {c: r.repetidas for c, r in self.relatorios.items() if r.repetidas}
        self.assertEqual(list(relatadas), ["VER_2026"])
        (r,) = relatadas["VER_2026"]
        self.assertEqual((r.arquivo, r.clas_mantida, r.clas_ignorada), ("LG065601.pdf", 10, 11))
        linhas = self.conn.execute(
            "SELECT r.clas FROM resultado r JOIN curso c ON c.id = r.curso_id"
            " JOIN edicao e ON e.id = c.edicao_id"
            " WHERE e.codigo = 'VER_2026' AND c.arquivo = ? AND r.inscricao = ?",
            (r.arquivo, r.inscricao)).fetchall()
        self.assertEqual([linha["clas"] for linha in linhas], [10])

    def test_lista_vazia_do_pas_2023(self):
        self.assertEqual(self.relatorios["PAS_2023"].listas_vazias, ["LG3051501.pdf"])

    def test_totais_do_catalogo(self):
        self.assertEqual(self._q(
            "SELECT count(*) FROM resultado r JOIN curso c ON c.id = r.curso_id"
            " JOIN edicao e ON e.id = c.edicao_id WHERE e.tipo != 'PAS'"), 168281)
        self.assertEqual(self._q(
            "SELECT count(*) FROM resultado r JOIN curso c ON c.id = r.curso_id"
            " JOIN edicao e ON e.id = c.edicao_id WHERE e.tipo = 'PAS'"), 23520)
        self.assertEqual(self._q("SELECT count(*) FROM pas_etapa"), 72274)
        self.assertEqual(self._q("SELECT count(*) FROM edicao"), 12)

    def test_conferencia_cronologica_sem_divergencia(self):
        # a extração concluiu sem erro e conferiu notas de E1/E2 de fato
        self.assertGreater(self.relatorios["PAS_2024"].conferencias, 0)
        self.assertGreater(self.relatorios["PAS_2025"].conferencias, 0)
        self.assertEqual(self.relatorios["PAS_2026"].conferencias, 16510)

    def test_busca_sobre_as_doze_edicoes(self):
        import time
        indice = Indice.do_banco(self.conn)
        self.assertEqual(len(indice.nomes), 80055)
        for q in ("pedro henrique de souza", "maria silva", "joao", "xyzqw"):
            t = time.perf_counter()
            indice.buscar(q)
            self.assertLess(time.perf_counter() - t, 0.3, q)
