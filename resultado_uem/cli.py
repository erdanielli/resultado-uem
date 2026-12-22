"""Linha de comando: ``python -m resultado_uem {coletar,extrair,preparar,servir}``."""
from __future__ import annotations

import argparse
import sys

from . import config
from .ambiente import AmbienteInvalido, checar_ambiente
from .config import edicao_por_id


def _edicoes(args) -> list:
    """Uma edição indicada, ou o catálogo inteiro."""
    return [edicao_por_id(args.edicao)] if args.edicao else list(config.CATALOGO)


def executar_coleta(edicoes, fetch=None, dir_cache=None) -> int:
    from .coleta import ColetaErro, coletar, fetch_http

    fetch = fetch or fetch_http
    falhas: list[str] = []
    for edicao in edicoes:
        try:
            rel = coletar(edicao, dir_cache, fetch)
        except ColetaErro as exc:
            print(f"{edicao.titulo}: erro: {exc}", file=sys.stderr)
            falhas.append(edicao.id)
            continue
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
            falhas.append(edicao.id)
            continue
        print(f"  cache: {edicao.dir_cache(dir_cache)}")
    if falhas:
        print(f"edições com falha: {', '.join(falhas)}", file=sys.stderr)
        return 1
    return 0


def _cmd_coletar(args) -> int:
    return executar_coleta(_edicoes(args))


def executar_extracao(edicoes, conn, dir_cache=None) -> int:
    from .extracao import ExtracaoErro, extrair_edicao

    falhas: list[str] = []
    for edicao in edicoes:
        try:
            rel = extrair_edicao(edicao, conn, dir_cache)
        except ExtracaoErro as exc:
            print(f"{edicao.titulo}: erro: {exc}", file=sys.stderr)
            falhas.append(edicao.id)
            continue
        print(f"{edicao.titulo}: {rel.cursos} cursos, {rel.resultados} resultados")
        if edicao.eh_pas:
            print(f"  Etapa 1: {rel.etapa1} registros; Etapa 2: {rel.etapa2} registros; "
                  f"{rel.conferencias} notas de etapas anteriores conferidas")
            for nome in rel.listas_vazias:
                print(f"  lista sem candidatos (ignorada): {nome}")
        for r in rel.repetidas:  # sem o nome: a saída também vai para o log do contêiner
            print(f"  linha repetida ignorada: {r.arquivo}, inscrição {r.inscricao} "
                  f"(mantida a classificação {r.clas_mantida}, ignorada a {r.clas_ignorada})")
    if falhas:
        print(f"edições com falha: {', '.join(falhas)}", file=sys.stderr)
        return 1
    return 0


def _cmd_extrair(args) -> int:
    from .db import conectar

    conn = conectar(config.CAMINHO_BANCO)
    try:
        codigo = executar_extracao(_edicoes(args), conn, config.DIR_CACHE)
    finally:
        conn.close()
    print(f"  banco: {config.CAMINHO_BANCO}")
    return codigo


def _cmd_preparar(args) -> int:
    from .preparo import preparar

    return preparar()


def _mensagem_subida(host: str, porta: int) -> str:
    if host == "0.0.0.0":
        return f"Consulta na porta {porta} em todas as interfaces (rede local; Ctrl+C encerra)"
    if host == "localhost" or host == "::1" or host.startswith("127."):
        return f"Consulta em http://{host}:{porta}/  (somente nesta máquina; Ctrl+C encerra)"
    return f"Consulta em http://{host}:{porta}/  (rede local; Ctrl+C encerra)"


def _cmd_servir(args) -> int:
    from .servidor import criar_servidor

    if not config.CAMINHO_BANCO.exists():
        print("aviso: banco não encontrado; a página avisará que nenhuma edição foi carregada",
              file=sys.stderr)
    srv = criar_servidor(config.CAMINHO_BANCO, args.porta, args.host)
    print(_mensagem_subida(args.host, args.porta))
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

    p = sub.add_parser("coletar", help="baixa os PDFs das edições para o cache local")
    p.add_argument("--edicao", default=None, help="uma só edição, p. ex. VER_2024 (padrão: todas)")
    p.set_defaults(func=_cmd_coletar)

    p = sub.add_parser("extrair", help="interpreta os PDFs do cache e grava o banco SQLite")
    p.add_argument("--edicao", default=None, help="uma só edição, p. ex. VER_2024 (padrão: todas)")
    p.set_defaults(func=_cmd_extrair)

    p = sub.add_parser("preparar", help="subida do contêiner: coleta edições faltantes e reextrai por versão")
    p.set_defaults(func=_cmd_preparar)

    p = sub.add_parser("servir", help="sobe a página de consulta (padrão: somente local)")
    p.add_argument("--porta", type=int, default=8000)
    p.add_argument("--host", default="127.0.0.1",
                   help="endereço de escuta (padrão 127.0.0.1; use o IP da rede local para o iPhone)")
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
