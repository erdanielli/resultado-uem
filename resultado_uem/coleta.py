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


_RE_PDF_ETAPA1 = re.compile(r"""href=["']?(LG1\d{3}000\.pdf)["']?(?=[\s>])""", re.IGNORECASE)
_RE_PDF_ETAPA2 = re.compile(r"""href=["']?(LG2\d{3}000\.pdf)["']?(?=[\s>])""", re.IGNORECASE)
_RE_ETAPA3_INDEX = re.compile(r"""href=["']?([^"'\s/<>]*etapa3_index\.html)["']?(?=[\s>])""", re.IGNORECASE)
# o listão alfabético: `listao.html` ou `etapa3_listao.html` (`listaoD.html` é por classificação)
_RE_LISTAO = re.compile(r"""href=["']?([^"'\s/<>]*listao\.html)["']?(?=[\s>])""", re.IGNORECASE)


def _obter(edicao: Edicao, url: str, fetch: Fetcher, o_que: str) -> str:
    try:
        return fetch(url).decode("utf-8", errors="replace")
    except Exception as exc:
        raise ColetaErro(
            f"não foi possível obter {o_que} da edição {edicao.id} em {url}: {exc}"
        ) from exc


def _um(regex: re.Pattern, html: str, edicao: Edicao, url: str, o_que: str) -> str:
    achados = sorted(set(regex.findall(html)))
    if len(achados) != 1:
        raise ColetaErro(
            f"esperado um link para {o_que} na edição {edicao.id} ({url}), "
            f"encontrados {len(achados)}"
        )
    return achados[0]


def _pdf_da_etapa(
    edicao: Edicao, etapa: int, regex: re.Pattern, html: str, fetch: Fetcher
) -> str:
    """O PDF das Etapas 1 ou 2: no índice da edição ou na página própria da etapa."""
    url = edicao.url_indice
    o_que = f"o PDF da Etapa {etapa}"
    if not regex.findall(html):
        # o PAS 2026 publica cada uma dessas etapas em `etapaN_index.html`
        link = re.compile(
            rf"""href=["']?([^"'\s/<>]*etapa{etapa}_index\.html)["']?(?=[\s>])""", re.IGNORECASE
        )
        pagina = _um(link, html, edicao, url, o_que)
        url = edicao.url_lista(pagina)
        html = _obter(edicao, url, fetch, f"a página da Etapa {etapa}")
    return _um(regex, html, edicao, url, o_que)


def _descobrir_pas(edicao: Edicao, fetch: Fetcher) -> list[str]:
    """Caminhos relativos ao cache: ``etapa1/…``, ``etapa2/…`` e ``etapa3/…``."""
    url = edicao.url_indice
    html = _obter(edicao, url, fetch, "o índice")
    etapa1 = _pdf_da_etapa(edicao, 1, _RE_PDF_ETAPA1, html, fetch)
    etapa2 = _pdf_da_etapa(edicao, 2, _RE_PDF_ETAPA2, html, fetch)
    pagina3 = _um(_RE_ETAPA3_INDEX, html, edicao, url, "a Etapa 3")
    url3 = edicao.url_lista(pagina3)
    listao = _um(_RE_LISTAO, _obter(edicao, url3, fetch, "o índice da Etapa 3"),
                 edicao, url3, "o listão da Etapa 3")
    url_listao = edicao.url_lista(listao)
    pdfs = sorted(set(_RE_LISTA.findall(_obter(edicao, url_listao, fetch, "o listão da Etapa 3"))))
    if not pdfs:
        raise ColetaErro(f"nenhuma lista encontrada no listão da edição {edicao.id} ({url_listao})")
    return [f"etapa1/{etapa1}", f"etapa2/{etapa2}", *(f"etapa3/{p}" for p in pdfs)]


def descobrir_listas(edicao: Edicao, fetch: Fetcher = fetch_http) -> list[str]:
    """Arquivos a coletar, relativos ao cache da edição.

    No vestibular são os da página do listão geral. No PAS são os das três etapas,
    em subpastas, descobertos pelo índice da edição e pelas
    páginas que ele liga.
    """
    if edicao.eh_pas:
        return _descobrir_pas(edicao, fetch)
    url = edicao.url_listao
    html = _obter(edicao, url, fetch, "o índice")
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
        destino.parent.mkdir(parents=True, exist_ok=True)
        if destino.exists():
            rel.ja_no_cache.append(nome)
            continue
        try:
            conteudo = fetch(edicao.url_lista(nome.rsplit("/", 1)[-1]))
            if not conteudo.startswith(b"%PDF"):
                raise ColetaErro("a resposta não é um PDF")
            _gravar_atomico(destino, conteudo)
            rel.baixadas.append(nome)
        except Exception as exc:
            rel.falhas[nome] = str(exc)
    return rel
