"""Contagens de referência de cada edição, medidas sobre os PDFs completos.

Cada edição só é testada se o cache dela está completo (rode a coleta).
"""
import tempfile
import unittest
from pathlib import Path

from resultado_uem.busca import Indice, consultar
from resultado_uem.config import edicao_por_id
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

    def test_total_das_sete_edicoes(self):
        if len(self.carregadas) != len(ESPERADO):
            self.skipTest("nem todas as edições estão coletadas")
        total = self.conn.execute("SELECT count(*) FROM resultado").fetchone()[0]
        self.assertEqual(total, 152106)

    def test_busca_sobre_as_sete_edicoes(self):
        if len(self.carregadas) != len(ESPERADO):
            self.skipTest("nem todas as edições estão coletadas")
        import time
        indice = Indice.do_banco(self.conn)
        self.assertEqual(len(indice.nomes), 40459)
        for q in ("pedro henrique de souza", "maria silva", "joao", "xyzqw"):
            t = time.perf_counter()
            indice.buscar(q)
            self.assertLess(time.perf_counter() - t, 0.3, q)

    def test_filtro_de_edicao_sobre_dados_reais(self):
        if len(self.carregadas) != len(ESPERADO):
            self.skipTest("nem todas as edições estão coletadas")
        indice = Indice.do_banco(self.conn)
        todas = consultar(self.conn, indice, "maria silva")
        self.assertGreater(len({c.edicao for c in todas.candidatos}), 1)
        so = consultar(self.conn, indice, "maria silva", edicao="VER_2024")
        self.assertTrue(so.candidatos)
        self.assertEqual({c.edicao for c in so.candidatos}, {"VER_2024"})
