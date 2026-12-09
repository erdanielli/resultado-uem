import unittest

from resultado_uem.ambiente import AmbienteInvalido, checar_ambiente


class AmbienteTest(unittest.TestCase):
    def test_ok_quando_pdftotext_presente(self):
        checar_ambiente()

    def test_falha_clara_sem_pdftotext(self):
        with self.assertRaises(AmbienteInvalido) as ctx:
            checar_ambiente(path="/nonexistent")
        self.assertIn("pdftotext", str(ctx.exception))
        self.assertIn("poppler", str(ctx.exception))
