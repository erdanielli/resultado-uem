"""Linha de comando: ``python -m resultado_uem {coletar,extrair,servir}``."""
from __future__ import annotations

import argparse
import sys

from . import config
from .ambiente import AmbienteInvalido, checar_ambiente
from .config import edicao_por_id


def _cmd_coletar(args) -> int:
    from .coleta import ColetaErro, coletar

    edicao = edicao_por_id(args.edicao)
    try:
        rel = coletar(edicao)
    except ColetaErro as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    print(f"{edicao.titulo}: {rel.descobertas} listas descobertas")
    if rel.baixadas:
        print(f"  baixadas agora: {len(rel.baixadas)}")
    if rel.ja_no_cache:
        print(f"  já no cache: {len(rel.ja_no_cache)}")
    if rel.ja_coletada:
        print("  a edição já está coletada")
    if rel.falhas:
        print(f"  NÃO coletadas ({len(rel.falhas)}):", file=sys.stderr)
        for nome, motivo in sorted(rel.falhas.items()):
            print(f"    {nome}: {motivo}", file=sys.stderr)
        return 1
    print(f"  cache: {edicao.dir_cache()}")
    return 0


def _cmd_extrair(args) -> int:
    from .db import conectar
    from .extracao import ExtracaoErro, extrair_edicao

    edicao = edicao_por_id(args.edicao)
    conn = conectar(config.CAMINHO_BANCO)
    try:
        rel = extrair_edicao(edicao, conn, config.DIR_CACHE)
    except ExtracaoErro as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    finally:
        conn.close()
    print(f"{edicao.titulo}: {rel.cursos} cursos, {rel.resultados} resultados")
    print(f"  banco: {config.CAMINHO_BANCO}")
    return 0


def _cmd_servir(args) -> int:
    from .servidor import criar_servidor

    if not config.CAMINHO_BANCO.exists():
        print("aviso: banco não encontrado; a página avisará que nenhuma edição foi carregada",
              file=sys.stderr)
    srv = criar_servidor(config.CAMINHO_BANCO, args.porta)
    print(f"Consulta em http://127.0.0.1:{args.porta}/  (somente nesta máquina; Ctrl+C encerra)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="resultado-uem", description=__doc__)
    sub = parser.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("coletar", help="baixa os PDFs de uma edição para o cache local")
    p.add_argument("--edicao", default=config.INVERNO_2026.id)
    p.set_defaults(func=_cmd_coletar)

    p = sub.add_parser("extrair", help="interpreta os PDFs do cache e grava o banco SQLite")
    p.add_argument("--edicao", default=config.INVERNO_2026.id)
    p.set_defaults(func=_cmd_extrair)

    p = sub.add_parser("servir", help="sobe a página de consulta (somente local)")
    p.add_argument("--porta", type=int, default=8000)
    p.set_defaults(func=_cmd_servir)

    args = parser.parse_args(argv)
    try:
        checar_ambiente()
    except AmbienteInvalido as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
