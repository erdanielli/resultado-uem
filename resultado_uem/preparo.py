"""Preparação do boot hospedado: coleta as edições faltantes e reextrai o banco por versão."""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path
from typing import Callable

from . import config

# fontes que decidem o conteúdo do banco; config.py guarda o catálogo
FONTES_DA_EXTRACAO = ("extracao.py", "extracao_pas.py", "normaliza.py", "db.py", "config.py")


def versao_extracao() -> str:
    """SHA-256 dos fontes de extração e da versão do ``pdftotext``."""
    h = hashlib.sha256()
    pacote = Path(__file__).parent
    for nome in FONTES_DA_EXTRACAO:
        h.update(nome.encode())
        h.update((pacote / nome).read_bytes())
    r = subprocess.run(["pdftotext", "-v"], capture_output=True, text=True)
    h.update((r.stdout + r.stderr).encode())
    return h.hexdigest()


def _aviso(msg: str) -> None:
    print(f"aviso: {msg}", file=sys.stderr)


def _coletar_faltantes(catalogo, dir_cache: Path, fetch) -> None:
    from .cli import executar_coleta

    faltantes = [e for e in catalogo if not e.dir_cache(dir_cache).is_dir()]
    for edicao in faltantes:
        try:
            if executar_coleta([edicao], fetch, dir_cache) != 0:
                _aviso(f"a coleta de {edicao.id} não terminou; a página sobe com o que houver")
        except Exception as exc:  # a página sobe de qualquer jeito
            _aviso(f"a coleta de {edicao.id} falhou: {exc}")


def _gravar_atomico(caminho: Path, texto: str) -> None:
    tmp = caminho.with_name(caminho.name + ".tmp")
    tmp.write_text(texto)
    os.replace(tmp, caminho)


def preparar(dir_dados: Path | None = None, catalogo=None, fetch=None,
             extrair: Callable | None = None,
             versao: Callable[[], str] = versao_extracao) -> int:
    """Devolve 0 (nada a fazer ou sucesso) ou 1 (a extração falhou; banco anterior mantido)."""
    from .cli import executar_extracao
    from .db import conectar

    dir_dados = Path(dir_dados or config.DIR_DADOS)
    catalogo = list(catalogo if catalogo is not None else config.CATALOGO)
    extrair = extrair or executar_extracao
    dir_cache = dir_dados / "cache"
    banco = dir_dados / "resultado.sqlite"
    novo = dir_dados / "resultado.sqlite.novo"
    marcador = dir_dados / "resultado.versao"

    dir_dados.mkdir(parents=True, exist_ok=True)
    novo.unlink(missing_ok=True)  # sobra de um boot interrompido

    if not dir_cache.is_dir() or not any(p.is_dir() for p in dir_cache.iterdir()):
        _aviso("volume sem seed: cache sem nenhuma edição; nada foi coletado")
        return 0

    _coletar_faltantes(catalogo, dir_cache, fetch)

    atual = versao()
    if banco.exists() and marcador.exists() and marcador.read_text().strip() == atual:
        print("banco em dia; nada a extrair")
        return 0

    conn = conectar(novo)
    try:
        codigo = extrair(catalogo, conn, dir_cache)
    except BaseException:
        conn.close()
        novo.unlink(missing_ok=True)
        raise
    conn.close()
    if codigo != 0:
        novo.unlink(missing_ok=True)
        _aviso("a extração falhou; o banco anterior foi mantido")
        return 1
    os.replace(novo, banco)
    _gravar_atomico(marcador, atual)
    print(f"banco extraído: {banco}")
    return 0
