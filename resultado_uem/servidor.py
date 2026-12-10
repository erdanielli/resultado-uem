"""Servidor local mínimo: página de consulta + endpoint de busca."""
from __future__ import annotations

import json
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .apresentacao import item_para_dict, rotulo_pas
from .busca import Indice, consultar
from .config import edicao_por_id, ordem_da_edicao
from .db import conectar

HOST_LOCAL = "127.0.0.1"
PAGINA = Path(__file__).with_name("pagina.html")
# arquivos estáticos por lista fixa: o caminho da URL nunca monta um caminho de arquivo
ESTATICOS = {
    "/icone.png": (Path(__file__).with_name("icone.png"), "image/png"),
    "/manifest.json": (Path(__file__).with_name("manifest.json"), "application/manifest+json"),
}
# pede aos buscadores que não indexem; não é proteção de acesso
ROBOTS = b"User-agent: *\nDisallow: /\n"


class Estado:
    """Dados carregados na subida: conexão, índice de nomes e resumo das edições."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn
        self.indice = Indice.do_banco(conn)
        linhas = conn.execute(
            "SELECT e.codigo, e.titulo, (SELECT count(DISTINCT r.inscricao) FROM resultado r"
            " JOIN curso c ON c.id = r.curso_id WHERE c.edicao_id = e.id) AS n FROM edicao e"
            " WHERE e.tipo != 'PAS'"
        ).fetchall()
        pas = [r[0] for r in conn.execute(
            "SELECT e.codigo FROM edicao e WHERE e.tipo = 'PAS' AND ("
            " EXISTS (SELECT 1 FROM pas_etapa p WHERE p.edicao_id = e.id)"
            " OR EXISTS (SELECT 1 FROM curso c JOIN resultado r ON r.curso_id = c.id"
            "            WHERE c.edicao_id = e.id))")]
        self.pas = rotulo_pas(pas) if pas else None
        # da mais recente para a mais antiga, como no seletor da página
        linhas.sort(key=lambda r: ordem_da_edicao(r["codigo"]), reverse=True)
        self.edicoes = [
            {"codigo": r["codigo"], "titulo": r["titulo"],
             "rotulo": edicao_por_id(r["codigo"]).rotulo, "candidatos": r["n"]}
            for r in linhas if r["n"]
        ]

    def status(self) -> dict:
        if not self.edicoes and not self.pas:
            return {
                "carregada": False,
                "mensagem": "Nenhuma edição foi carregada. Execute a coleta e a extração: "
                "python3 -m resultado_uem coletar && python3 -m resultado_uem extrair",
            }
        return {"carregada": True, "edicoes": self.edicoes, "pas": self.pas}

    def buscar(self, consulta: str) -> dict:
        if not self.edicoes and not self.pas:
            return {"candidatos": [], "motivo": self.status()["mensagem"]}
        resp = consultar(self.conn, self.indice, consulta)
        return {
            "candidatos": [item_para_dict(c) for c in resp.candidatos],
            "motivo": resp.motivo,
        }


def _handler(estado: Estado):
    class Handler(BaseHTTPRequestHandler):
        def _enviar(self, codigo: int, tipo: str, corpo: bytes) -> None:
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(corpo)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Robots-Tag", "noindex, nofollow")
            self.end_headers()
            self.wfile.write(corpo)

        def _json(self, dados: dict, codigo: int = 200) -> None:
            self._enviar(codigo, "application/json; charset=utf-8",
                         json.dumps(dados, ensure_ascii=False).encode())

        def do_GET(self) -> None:  # noqa: N802
            url = urlparse(self.path)
            if url.path == "/":
                self._enviar(200, "text/html; charset=utf-8", PAGINA.read_bytes())
            elif url.path in ESTATICOS:
                arquivo, tipo = ESTATICOS[url.path]
                self._enviar(200, tipo, arquivo.read_bytes())
            elif url.path == "/robots.txt":
                self._enviar(200, "text/plain; charset=utf-8", ROBOTS)
            elif url.path == "/api/status":
                self._json(estado.status())
            elif url.path == "/api/busca":
                params = parse_qs(url.query)
                q = params.get("q", [""])[0]
                self._json(estado.buscar(q))
            else:
                self._json({"erro": "não encontrado"}, 404)

        def log_message(self, *args) -> None:  # silencioso: nomes não vão para o log
            pass

    return Handler


def criar_servidor(caminho_banco: Path | str, porta: int = 8000,
                   host: str = HOST_LOCAL) -> HTTPServer:
    """Liga apenas à interface local por padrão (loopback)."""
    estado = Estado(conectar(caminho_banco, compartilhada=True))
    return HTTPServer((host, porta), _handler(estado))
