import json
import socket
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from resultado_uem.apresentacao import situacao_texto
from resultado_uem.busca import Opcao
from resultado_uem.config import INVERNO_2026
from resultado_uem.db import conectar
from resultado_uem.extracao import extrair_edicao
from resultado_uem.servidor import criar_servidor

CACHE = Path(__file__).resolve().parent.parent / "dados" / "cache"
TEM_CACHE = len(list(INVERNO_2026.dir_cache(CACHE).glob("*.pdf"))) == 84


def op(**kw):
    base = dict(curso_codigo="1", curso_nome="X", turno="Noturno", campus="Maringá",
                objetivas=1.0, redacao=1.0, final=2.0, ausente=False, empate=False,
                clas=1, situacao_raw="", resultado="aprovado", opcao=1,
                cota="universal", cota_origem=None)
    base.update(kw)
    return Opcao(**base)


class SituacaoTextoTest(unittest.TestCase):
    def test_textos(self):
        t = situacao_texto(op(situacao_raw="Ap.Univ-1"))
        self.assertIn("Aprovado em 1ª opção", t)
        self.assertIn("universal", t)
        self.assertNotIn("Ap.Univ", t)
        t = situacao_texto(op(resultado="lista-espera", opcao=3, cota="pcd"))
        self.assertIn("lista de espera", t)
        self.assertIn("3ª opção", t)
        self.assertIn("PcD", t)
        t = situacao_texto(op(cota_origem="pcd"))
        self.assertIn("remanejada", t)
        self.assertIn("PcD", t)


def subir(banco):
    srv = criar_servidor(banco, porta=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def get(srv, caminho):
    with urllib.request.urlopen(f"http://127.0.0.1:{srv.server_port}{caminho}", timeout=10) as r:
        return r.read()


class SemDadosTest(unittest.TestCase):
    def test_nenhuma_edicao(self):
        with tempfile.TemporaryDirectory() as d:
            srv = subir(Path(d) / "vazio.sqlite")
            try:
                st = json.loads(get(srv, "/api/status"))
                self.assertFalse(st["carregada"])
                self.assertIn("coleta", st["mensagem"])
                self.assertIn("extra", st["mensagem"])
                b = json.loads(get(srv, "/api/busca?q=maria"))
                self.assertEqual(b["candidatos"], [])
                self.assertTrue(b["motivo"])
            finally:
                srv.shutdown(); srv.server_close()


@unittest.skipUnless(TEM_CACHE, "cache do Inverno 2026 ausente (rode a coleta)")
class ServidorRealTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        banco = Path(cls.tmp.name) / "t.sqlite"
        conn = conectar(banco)
        extrair_edicao(INVERNO_2026, conn, CACHE)
        conn.close()
        cls.srv = subir(banco)

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close(); cls.tmp.cleanup()

    def busca(self, q):
        return json.loads(get(self.srv, "/api/busca?q=" + urllib.parse.quote(q)))

    def test_status_inicial(self):
        st = json.loads(get(self.srv, "/api/status"))
        self.assertEqual(st, {"carregada": True, "edicao": "Inverno 2026", "candidatos": 10570})
        self.assertIn(b"<input", get(self.srv, "/"))

    def test_tres_blocos_para_homonimos(self):
        r = self.busca("PEDRO HENRIQUE DE SOUZA")
        blocos = [c for c in r["candidatos"] if c["nome"] == "PEDRO HENRIQUE DE SOUZA"]
        self.assertEqual(len(blocos), 3)
        self.assertEqual(len({c["inscricao"] for c in blocos}), 3)

    def test_nenhum_codigo_abreviado(self):
        for nome in ("pedro henrique de souza", "maria silva", "joao"):
            texto = json.dumps(self.busca(nome), ensure_ascii=False)
            for sit in ("Ap.Univ", "L.Espera", "Ct.Soc", "Ct.PcD"):
                self.assertNotIn(sit, texto)

    def test_empate_sinalizado(self):
        r = self.busca("OLAVO AUGUSTO JUNQUEIRA FURLANETO")
        ops = [o for c in r["candidatos"] for o in c["opcoes"]]
        self.assertTrue(any(o["empate"] for o in ops))

    def test_sem_resultado_e_consulta_curta(self):
        self.assertEqual(self.busca("qwxzv kjhgf")["candidatos"], [])
        self.assertTrue(self.busca("ab")["motivo"])

    def test_somente_loopback(self):
        self.assertEqual(self.srv.server_address[0], "127.0.0.1")
        # IP não-loopback desta máquina (se houver) não atende
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("10.255.255.255", 1))
            ip = s.getsockname()[0]
        except OSError:
            ip = None
        finally:
            s.close()
        if ip and not ip.startswith("127."):
            with self.assertRaises(OSError):
                socket.create_connection((ip, self.srv.server_port), timeout=3).close()
