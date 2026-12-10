import json
import socket
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from resultado_uem.apresentacao import (
    COTA_ROTULO,
    candidato_para_dict,
    opcao_para_dict,
    situacao_texto,
    turma_para_dict,
)
from resultado_uem.busca import Opcao
from resultado_uem.config import INVERNO_2026, Edicao
from resultado_uem.db import conectar
from resultado_uem.extracao import extrair_edicao
from resultado_uem.servidor import criar_servidor

CACHE = Path(__file__).resolve().parent.parent / "dados" / "cache"
VERAO_2024 = Edicao("VER", 2024)
TEM_CACHE = (len(list(INVERNO_2026.dir_cache(CACHE).glob("*.pdf"))) == 84
             and len(list(VERAO_2024.dir_cache(CACHE).glob("*.pdf"))) == 89)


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
        t = situacao_texto(op(cota_origem="universal", opcao=3))
        self.assertIn("vaga não preenchida da concorrência universal", t)
        self.assertNotIn("remanejada", t)
        self.assertNotIn("cota universal", t)


class RotulosOpcaoTest(unittest.TestCase):
    def test_cinco_rotulos_de_cota(self):
        self.assertEqual(COTA_ROTULO, {"universal": "Universal", "social": "Social",
                                       "social-negros": "Social·Negros", "negros": "Negros",
                                       "pcd": "PcD"})

    def test_origem_por_cota_e_pela_universal(self):
        from resultado_uem.busca import Candidato
        c = Candidato("INV_2026", "1-0", "X", 100.0, [
            op(cota="pcd", cota_origem="social"), op(cota="social", cota_origem="universal"),
            op()])
        d = candidato_para_dict(c)
        self.assertEqual(d["edicao_rotulo"], "01/2026")
        self.assertEqual([(o["cota_rotulo"], o["origem_rotulo"]) for o in d["opcoes"]],
                         [("PcD", "Social"), ("Social", "Universal"), ("Universal", None)])
        self.assertIn("situacao", d["opcoes"][0])


class SituacaoSemOpcaoTest(unittest.TestCase):
    def test_aprovado_por_cota_sem_opcao(self):
        o = op(opcao=None, cota="social")
        self.assertEqual(situacao_texto(o), "Aprovado — cota social")
        d = opcao_para_dict(o)
        self.assertEqual((d["opcao"], d["detalhe"], d["cota_rotulo"]), (None, "Cota social", "Social"))

    def test_lista_de_espera_sem_opcao_nem_cota(self):
        o = op(resultado="lista-espera", opcao=None, cota=None)
        self.assertEqual(situacao_texto(o), "Em lista de espera")
        d = opcao_para_dict(o)
        self.assertEqual((d["detalhe"], d["cota_rotulo"]), ("", None))

    def test_com_opcao_o_detalhe_continua_o_mesmo(self):
        self.assertEqual(opcao_para_dict(op(opcao=2, cota="social"))["detalhe"], "2ª opção · Social")


class TurmaParaDictTest(unittest.TestCase):
    def _turma(self, etapas, e3):
        from tests.test_busca import _banco_pas
        from resultado_uem.busca import expandir_pas, Acerto
        conn = _banco_pas(etapas=etapas, e3=e3)
        return expandir_pas(conn, [Acerto("MARIA SILVA", 100.0)])[0]

    def test_turma_com_tres_etapas(self):
        t = self._turma(
            [("PAS_2023", 1, "202311111-1", "MARIA SILVA"),
             ("PAS_2024", 2, "202311111-1", "MARIA SILVA")],
            [("PAS_2025", "202311111-1", "MARIA SILVA", 1, "aprovado")])
        d = turma_para_dict(t)
        self.assertEqual((d["tipo"], d["rotulo"], d["rotulo_extenso"]),
                         ("pas", "PAS 2023–2025", "Programa de Avaliação Seriada"))
        self.assertEqual([(e["etapa"], e["ano"]) for e in d["etapas"]],
                         [(1, 2023), (2, 2024), (3, 2025)])
        e3 = d["etapas"][2]
        self.assertEqual((e3["total"], len(e3["opcoes"])), (100.0, 1))

    def test_etapa_conhecida_so_pela_etapa_3(self):
        t = self._turma([], [("PAS_2023", "202111111-1", "MARIA SILVA", None, "lista-espera")])
        d = turma_para_dict(t)
        self.assertEqual(d["rotulo"], "PAS 2023")
        e1, e2, e3 = d["etapas"]
        self.assertEqual((e1["ano"], e1["total"], e1["objetivas"], e1["redacao"]),
                         (None, 80.0, None, None))
        self.assertEqual((e2["ano"], e2["total"]), (None, 90.0))
        self.assertEqual(e3["opcoes"][0]["situacao"], "Em lista de espera")

    def test_turma_sem_etapa_3(self):
        t = self._turma([("PAS_2024", 1, "202411111-1", "MARIA SILVA"),
                         ("PAS_2025", 2, "202411111-1", "MARIA SILVA")], [])
        d = turma_para_dict(t)
        self.assertEqual([e["etapa"] for e in d["etapas"]], [1, 2])
        self.assertNotIn("opcoes", d["etapas"][1])

    def test_ausente(self):
        from tests.test_busca import _banco_pas
        from resultado_uem.busca import expandir_pas, Acerto
        conn = _banco_pas(etapas=[("PAS_2025", 2, "202511111-1", "MARIA SILVA")])
        conn.execute("UPDATE pas_etapa SET ausente = 1, objetivas = NULL, redacao = NULL,"
                     " total = NULL")
        d = turma_para_dict(expandir_pas(conn, [Acerto("MARIA SILVA", 100.0)])[0])
        self.assertEqual((d["etapas"][0]["ausente"], d["etapas"][0]["total"]), (True, None))


class StatusPasTest(unittest.TestCase):
    def test_com_e_sem_pas(self):
        from tests.test_busca import _banco_pas
        from resultado_uem.servidor import Estado
        sem = Estado(_banco_pas(vestibular=[("INV_2026", "1-0", "MARIA SILVA")]))
        self.assertIsNone(sem.status()["pas"])
        com = Estado(_banco_pas(
            vestibular=[("INV_2026", "1-0", "MARIA SILVA")],
            etapas=[("PAS_2023", 1, "202311111-1", "MARIA SILVA"),
                    ("PAS_2025", 2, "202311111-1", "MARIA SILVA")]))
        st = com.status()
        self.assertEqual(st["pas"], "PAS 2023–2025")
        self.assertEqual([e["codigo"] for e in st["edicoes"]], ["INV_2026"])
        r = com.buscar("maria silva")
        self.assertEqual([c["tipo"] for c in r["candidatos"]], ["vestibular", "pas"])

    def test_so_pas_conta_como_carregada(self):
        from tests.test_busca import _banco_pas
        from resultado_uem.servidor import Estado
        st = Estado(_banco_pas(etapas=[("PAS_2025", 1, "202511111-1", "MARIA SILVA")])).status()
        self.assertTrue(st["carregada"])
        self.assertEqual((st["edicoes"], st["pas"]), ([], "PAS 2025"))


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


class NaoIndexacaoTest(unittest.TestCase):
    def test_cabecalho_em_todas_as_respostas_e_robots(self):
        with tempfile.TemporaryDirectory() as d:
            srv = subir(Path(d) / "vazio.sqlite")
            base = f"http://127.0.0.1:{srv.server_port}"
            try:
                for caminho in ("/", "/icone.png", "/api/status", "/api/busca?q=maria",
                                "/robots.txt"):
                    with urllib.request.urlopen(base + caminho, timeout=10) as r:
                        self.assertEqual(r.headers["X-Robots-Tag"], "noindex, nofollow", caminho)
                with self.assertRaises(urllib.error.HTTPError) as cm:
                    urllib.request.urlopen(base + "/nao-existe", timeout=10)
                self.assertEqual(cm.exception.code, 404)
                self.assertEqual(cm.exception.headers["X-Robots-Tag"], "noindex, nofollow")
                with urllib.request.urlopen(base + "/robots.txt", timeout=10) as r:
                    self.assertEqual(r.headers["Content-Type"], "text/plain; charset=utf-8")
                    corpo = r.read().decode()
                self.assertIn("User-agent: *", corpo)
                self.assertIn("Disallow: /", corpo)
            finally:
                srv.shutdown(); srv.server_close()


@unittest.skipUnless(TEM_CACHE, "cache do Inverno 2026 e do Verão 2024 ausente (rode a coleta)")
class ServidorRealTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        banco = Path(cls.tmp.name) / "t.sqlite"
        conn = conectar(banco)
        extrair_edicao(INVERNO_2026, conn, CACHE)
        extrair_edicao(VERAO_2024, conn, CACHE)
        conn.close()
        cls.srv = subir(banco)

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close(); cls.tmp.cleanup()

    def busca(self, q, edicao=None):
        url = "/api/busca?q=" + urllib.parse.quote(q)
        if edicao is not None:
            url += "&edicao=" + urllib.parse.quote(edicao)
        return json.loads(get(self.srv, url))

    def test_status_inicial(self):
        st = json.loads(get(self.srv, "/api/status"))
        self.assertEqual(st, {"carregada": True, "pas": None, "edicoes": [
            {"codigo": "INV_2026", "titulo": "Inverno 2026", "rotulo": "01/2026",
             "candidatos": 10570},
            {"codigo": "VER_2024", "titulo": "Verão 2024", "rotulo": "02/2024",
             "candidatos": 7061},
        ]})
        self.assertIn(b"<input", get(self.srv, "/"))

    def test_busca_em_todas_as_edicoes_mais_recente_primeiro(self):
        todas = self.busca("maria silva")
        self.assertEqual({c["edicao"] for c in todas["candidatos"]}, {"INV_2026", "VER_2024"})
        titulos = {c["edicao"]: c["edicao_titulo"] for c in todas["candidatos"]}
        self.assertEqual(titulos, {"INV_2026": "Inverno 2026", "VER_2024": "Verão 2024"})
        rotulos = {c["edicao"]: c["edicao_rotulo"] for c in todas["candidatos"]}
        self.assertEqual(rotulos, {"INV_2026": "01/2026", "VER_2024": "02/2024"})
        ordem = [c["edicao"] for c in todas["candidatos"]]
        self.assertEqual(ordem, sorted(ordem, key=lambda e: e != "INV_2026"))

    def test_parametro_edicao_e_ignorado(self):
        todas = self.busca("maria silva")
        self.assertEqual(self.busca("maria silva", "VER_2024")["candidatos"], todas["candidatos"])
        self.assertEqual(self.busca("maria silva", "INV_2023")["candidatos"], todas["candidatos"])

    def test_opcoes_trazem_rotulos(self):
        o = self.busca("maria silva")["candidatos"][0]["opcoes"][0]
        self.assertIn(o["cota_rotulo"], {"Universal", "Social", "Social·Negros", "Negros", "PcD"})
        self.assertIn("origem_rotulo", o)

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

    def test_pagina_para_iphone(self):
        html = get(self.srv, "/").decode()
        for trecho in ("viewport-fit=cover", 'autocorrect="off"', 'autocapitalize="off"',
                       'spellcheck="false"', 'enterkeyhint="search"', 'inputmode="search"',
                       "env(safe-area-inset-top)", "font-size: 17px", "blur()",
                       'rel="apple-touch-icon"', 'rel="manifest"',
                       'name="apple-mobile-web-app-title" content="UEM"'):
            self.assertIn(trecho, html)
        self.assertNotIn("<select", html)
        self.assertNotIn("https://", html.replace("https://lucide.dev", ""))

    def test_pagina_destaca_pas_e_oculta_cartao(self):
        html = get(self.srv, "/").decode()
        for trecho in ("--pas-cartao", ".cand.pas", "touch-action: pan-y", 'id="toast"',
                       'id="i-eye-off"'):
            self.assertIn(trecho, html)

    def test_estaticos(self):
        base = f"http://127.0.0.1:{self.srv.server_port}"
        for caminho, tipo in (("/icone.png", "image/png"),
                              ("/manifest.json", "application/manifest+json")):
            with urllib.request.urlopen(base + caminho, timeout=10) as r:
                self.assertEqual(r.headers["Content-Type"], tipo)
                self.assertTrue(r.read())
        for caminho in ("/../db.py", "/pagina.html", "/%2e%2e/db.py"):
            with self.assertRaises(urllib.error.HTTPError) as cm:
                urllib.request.urlopen(base + caminho, timeout=10)
            self.assertEqual(cm.exception.code, 404)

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
