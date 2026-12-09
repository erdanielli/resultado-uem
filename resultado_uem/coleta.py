"""Descoberta e download (com cache) das listas de uma edição."""
from __future__ import annotations

import os
import re
import tempfile
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from .config import Edicao

Fetcher = Callable[[str], bytes]

_RE_LISTA = re.compile(r"""href=["']?([^"'\s/<>]+\.pdf)["']?(?=[\s>])""", re.IGNORECASE)


class ColetaErro(RuntimeError):
    pass


def fetch_http(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "resultado-uem/0.1"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def descobrir_listas(edicao: Edicao, fetch: Fetcher = fetch_http) -> list[str]:
    """Nomes de arquivo das listas publicadas na página do listão geral."""
    url = edicao.url_listao
    try:
        html = fetch(url).decode("utf-8", errors="replace")
    except Exception as exc:
        raise ColetaErro(
            f"não foi possível obter o índice da edição {edicao.id} em {url}: {exc}"
        ) from exc
    arquivos = sorted(set(_RE_LISTA.findall(html)))
    if not arquivos:
        raise ColetaErro(f"nenhuma lista encontrada no índice da edição {edicao.id} ({url})")
    return arquivos


@dataclass
class RelatorioColeta:
    edicao: str
    descobertas: int = 0
    baixadas: list[str] = field(default_factory=list)
    ja_no_cache: list[str] = field(default_factory=list)
    falhas: dict[str, str] = field(default_factory=dict)

    @property
    def ja_coletada(self) -> bool:
        return not self.baixadas and not self.falhas


def _gravar_atomico(destino: Path, conteudo: bytes) -> None:
    fd, tmp = tempfile.mkstemp(dir=destino.parent, prefix=destino.name, suffix=".part")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(conteudo)
        os.replace(tmp, destino)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def coletar(
    edicao: Edicao,
    dir_cache: Path | None = None,
    fetch: Fetcher = fetch_http,
) -> RelatorioColeta:
    """Baixa para o cache as listas que ainda faltam. Falhas são isoladas por lista."""
    arquivos = descobrir_listas(edicao, fetch)  # falha aqui não toca no cache
    destino_dir = edicao.dir_cache(dir_cache)
    destino_dir.mkdir(parents=True, exist_ok=True)
    rel = RelatorioColeta(edicao=edicao.id, descobertas=len(arquivos))
    for nome in arquivos:
        destino = destino_dir / nome
        if destino.exists():
            rel.ja_no_cache.append(nome)
            continue
        try:
            conteudo = fetch(edicao.url_lista(nome))
            if not conteudo.startswith(b"%PDF"):
                raise ColetaErro("a resposta não é um PDF")
            _gravar_atomico(destino, conteudo)
            rel.baixadas.append(nome)
        except Exception as exc:
            rel.falhas[nome] = str(exc)
    return rel
