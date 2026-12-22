import unittest

from resultado_uem.config import CATALOGO, edicao_por_id, ordem_da_edicao


class RotuloTest(unittest.TestCase):
    def test_rotulo(self):
        self.assertEqual(edicao_por_id("INV_2026").rotulo, "01/2026")
        self.assertEqual(edicao_por_id("VER_2025").rotulo, "02/2025")
        self.assertEqual(edicao_por_id("INV_2026").titulo, "Inverno 2026")


class CatalogoTest(unittest.TestCase):
    def test_ordem_do_mais_recente_ao_mais_antigo(self):
        ids = [e.id for e in sorted(CATALOGO, key=lambda e: e.ordem, reverse=True)]
        self.assertEqual(ids, ["PAS_2026", "VER_2026", "INV_2026", "PAS_2025", "VER_2025", "INV_2025", "PAS_2024",
                               "VER_2024", "INV_2024", "PAS_2023", "VER_2023", "INV_2023"])

    def test_catalogo_com_pas(self):
        self.assertEqual(len(CATALOGO), 12)
        self.assertEqual([e.id for e in CATALOGO if e.tipo == "PAS"],
                         ["PAS_2023", "PAS_2024", "PAS_2025", "PAS_2026"])

    def test_edicao_pas(self):
        e = edicao_por_id("pas_2025")
        self.assertEqual((e.id, e.titulo, e.ordem), ("PAS_2025", "PAS 2025", (2025, 2)))

    def test_ordem_por_codigo(self):
        self.assertLess(ordem_da_edicao("INV_2025"), ordem_da_edicao("VER_2025"))
        self.assertLess(ordem_da_edicao("VER_2025"), ordem_da_edicao("INV_2026"))
        self.assertEqual(edicao_por_id("ver_2024").titulo, "Verão 2024")
