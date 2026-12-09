"""Servidor local mínimo: página de consulta + endpoint de busca."""
from __future__ import annotations

import json
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .apresentacao import candidato_para_dict
from .busca import Indice, consultar
from .db import conectar

HOST_LOCAL = "127.0.0.1"
PAGINA = Path(__file__).with_name("pagina.html")


class Estado:
    """Dados carregados na subida: conexão, índice de nomes e resumo da edição."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn
        self.indice = Indice.do_banco(conn)
        ed = conn.execute(
            "SELECT e.titulo, (SELECT count(DISTINCT r.inscricao) FROM resultado r"
            " JOIN curso c ON c.id = r.curso_id WHERE c.edicao_id = e.id) AS n"
            " FROM edicao e ORDER BY e.ano DESC, e.tipo LIMIT 1"
        ).fetchone()
        self.edicao = ed["titulo"] if ed else None
        self.candidatos = ed["n"] if ed else 0

    def status(self) -> dict:
        if not self.edicao or not self.candidatos:
            return {
                "carregada": False,
                "mensagem": "Nenhuma edição foi carregada. Execute a coleta e a extração: "
                "python3 -m resultado_uem coletar && python3 -m resultado_uem extrair",
            }
        return {"carregada": True, "edicao": self.edicao, "candidatos": self.candidatos}

    def buscar(self, consulta: str) -> dict:
        if not self.status()["carregada"]:
            return {"candidatos": [], "motivo": self.status()["mensagem"]}
        resp = consultar(self.conn, self.indice, consulta)
        return {
            "candidatos": [candidato_para_dict(c) for c in resp.candidatos],
            "motivo": resp.motivo,
        }


def _handler(estado: Estado):
    class Handler(BaseHTTPRequestHandler):
        def _enviar(self, codigo: int, tipo: str, corpo: bytes) -> None:
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(corpo)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(corpo)

        def _json(self, dados: dict, codigo: int = 200) -> None:
            self._enviar(codigo, "application/json; charset=utf-8",
                         json.dumps(dados, ensure_ascii=False).encode())

        def do_GET(self) -> None:  # noqa: N802
            url = urlparse(self.path)
            if url.path == "/":
                self._enviar(200, "text/html; charset=utf-8", PAGINA.read_bytes())
            elif url.path == "/api/status":
                self._json(estado.status())
            elif url.path == "/api/busca":
                q = parse_qs(url.query).get("q", [""])[0]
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
