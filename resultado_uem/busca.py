"""Busca difusa de candidatos por nome.

A pontuação exige que *cada token da consulta* tenha correspondência em algum
token do nome publicado (o ``WRatio`` padrão empata `adriana frota` entre
``ADRIANA SANTOS FROTA`` e ``RHAYRA ADRIANA OLIVEIRA BALESTRIM``). A nota final
combina a média das melhores correspondências por token com a similaridade do
nome inteiro, o que faz o nome exato vencer o nome apenas contido.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field

from rapidfuzz import fuzz, process

from .config import ordem_da_edicao
from .normaliza import normalizar

MIN_CARACTERES = 3
LIMITE_RESULTADOS = 20  # nomes distintos devolvidos
LIMIAR_TOKEN = 70.0  # similaridade mínima de cada token da consulta
LIMIAR_NOTA = 75.0  # nota mínima do nome
PESO_TOKENS = 0.7
PESO_NOME = 0.3


@dataclass
class Acerto:
    nome_norm: str
    nota: float


@dataclass
class RespostaBusca:
    acertos: list[Acerto] = field(default_factory=list)
    motivo: str | None = None  # preenchido quando a consulta é recusada


class Indice:
    """Nomes distintos em memória; nenhum índice persistente a manter."""

    def __init__(self, entradas: list[str]) -> None:
        """Cada entrada é um nome normalizado."""
        self.nomes = sorted(set(entradas))
        vocab: dict[str, int] = {}
        self.tokens_do_nome: list[tuple[int, ...]] = []
        for nome in self.nomes:
            self.tokens_do_nome.append(
                tuple(vocab.setdefault(t, len(vocab)) for t in nome.split())
            )
        self.vocabulario = list(vocab)

    @classmethod
    def do_banco(cls, conn: sqlite3.Connection) -> "Indice":
        rows = conn.execute(
            "SELECT nome_norm FROM resultado UNION SELECT nome_norm FROM pas_etapa"
        )
        return cls([r[0] for r in rows])

    def buscar(
        self,
        consulta: str,
        limite: int = LIMITE_RESULTADOS,
        limiar_nota: float = LIMIAR_NOTA,
        limiar_token: float = LIMIAR_TOKEN,
    ) -> RespostaBusca:
        q = normalizar(consulta)
        uteis = sum(ch.isalnum() for ch in q)
        if not uteis:
            return RespostaBusca(motivo="A consulta está vazia.")
        if uteis < MIN_CARACTERES:
            return RespostaBusca(
                motivo=f"Digite pelo menos {MIN_CARACTERES} caracteres do nome."
            )
        q_tokens = q.split()
        if not self.nomes:
            return RespostaBusca()

        # similaridade de cada token da consulta contra o vocabulário (só os que
        # passam do limiar), como {índice do token: nota}
        sim = [
            {
                idx: nota
                for _, nota, idx in process.extract(
                    t, self.vocabulario, scorer=fuzz.ratio,
                    score_cutoff=limiar_token, limit=None,
                )
            }
            for t in q_tokens
        ]

        acertos: list[Acerto] = []
        for i, toks in enumerate(self.tokens_do_nome):
            melhores = []
            for tabela in sim:
                m = max((tabela.get(t, 0.0) for t in toks), default=0.0)
                if m < limiar_token:
                    break
                melhores.append(m)
            else:
                nota = PESO_TOKENS * (sum(melhores) / len(melhores)) + PESO_NOME * fuzz.ratio(
                    q, self.nomes[i]
                )
                if nota >= limiar_nota:
                    acertos.append(Acerto(self.nomes[i], nota))
        acertos.sort(key=lambda a: (-a.nota, a.nome_norm))
        return RespostaBusca(acertos[:limite])


def pontuar(consulta: str, nome: str) -> float:
    """Nota (0-100) de um nome contra a consulta, sem aplicar limiares."""
    q, n = normalizar(consulta), normalizar(nome)
    nt = n.split()
    melhores = [max((fuzz.ratio(t, x) for x in nt), default=0.0) for t in q.split()]
    if not melhores:
        return 0.0
    return PESO_TOKENS * sum(melhores) / len(melhores) + PESO_NOME * fuzz.ratio(q, n)


# --------------------------------------------------- expansão em candidatos


@dataclass
class Opcao:
    curso_codigo: str
    curso_nome: str
    turno: str
    campus: str
    objetivas: float | None
    redacao: float | None
    final: float | None
    ausente: bool
    empate: bool
    clas: int
    situacao_raw: str
    resultado: str
    opcao: int | None
    cota: str | None
    cota_origem: str | None


@dataclass
class Candidato:
    edicao: str
    inscricao: str
    nome: str
    nota: float
    opcoes: list[Opcao]


def expandir(conn: sqlite3.Connection, acertos: list[Acerto]) -> list[Candidato]:
    """Candidatos (agrupados por edição e inscrição, nunca por nome) de cada acerto."""
    saida: list[Candidato] = []
    for acerto in acertos:
        rows = conn.execute(
            """SELECT e.codigo AS edicao, r.inscricao, r.nome, c.codigo AS curso_codigo,
                      c.nome AS curso_nome, c.turno, c.campus, r.objetivas, r.redacao,
                      r.final, r.ausente, r.empate, r.clas, r.situacao_raw, r.resultado,
                      r.opcao, r.cota, r.cota_origem
               FROM resultado r JOIN curso c ON c.id = r.curso_id
                    JOIN edicao e ON e.id = c.edicao_id
               WHERE r.nome_norm = ? AND e.tipo != 'PAS'
               ORDER BY r.inscricao, r.opcao, c.codigo""",
            (acerto.nome_norm,),
        ).fetchall()
        grupos: dict[tuple[str, str], Candidato] = {}
        for r in rows:
            chave = (r["edicao"], r["inscricao"])
            cand = grupos.get(chave)
            if cand is None:
                cand = grupos[chave] = Candidato(
                    r["edicao"], r["inscricao"], r["nome"], acerto.nota, []
                )
            cand.opcoes.append(
                Opcao(
                    r["curso_codigo"], r["curso_nome"], r["turno"], r["campus"],
                    r["objetivas"], r["redacao"], r["final"], bool(r["ausente"]),
                    bool(r["empate"]), r["clas"], r["situacao_raw"], r["resultado"],
                    r["opcao"], r["cota"], r["cota_origem"],
                )
            )
        saida.extend(grupos.values())
    return saida


# ------------------------------------------------------------------ PAS


@dataclass
class EtapaPas:
    """Linha das Etapas 1 e 2 de uma edição do PAS."""
    edicao: str
    etapa: int
    nome: str
    objetivas: float | None
    redacao: float | None
    total: float | None
    ausente: bool


@dataclass
class Etapa3Pas:
    """Etapa 3 de uma edição do PAS: as opções de curso e as notas por etapa."""
    edicao: str
    nome: str
    nota_e3: float | None
    nota_e2: float | None
    nota_e1: float | None
    opcoes: list[Opcao]


@dataclass
class TurmaPas:
    """Todas as linhas de uma inscrição do PAS, de qualquer etapa e edição."""
    inscricao: str
    nota: float
    nome: str
    etapas12: list[EtapaPas]
    etapas3: list[Etapa3Pas]

    @property
    def edicoes(self) -> list[str]:
        """Edições do PAS em que a inscrição aparece, da mais antiga para a mais recente."""
        codigos = {e.edicao for e in self.etapas12} | {e.edicao for e in self.etapas3}
        return sorted(codigos, key=ordem_da_edicao)

    @property
    def edicao(self) -> str:
        """A edição mais recente, que posiciona a turma na ordenação."""
        return self.edicoes[-1]


def _turma(conn: sqlite3.Connection, inscricao: str, nota: float) -> TurmaPas:
    etapas12 = [
        EtapaPas(r["edicao"], r["etapa"], r["nome"], r["objetivas"], r["redacao"],
                 r["total"], bool(r["ausente"]))
        for r in conn.execute(
            """SELECT e.codigo AS edicao, p.etapa, p.nome, p.objetivas, p.redacao, p.total,
                      p.ausente
               FROM pas_etapa p JOIN edicao e ON e.id = p.edicao_id
               WHERE p.inscricao = ?""", (inscricao,))
    ]
    grupos: dict[str, Etapa3Pas] = {}
    for r in conn.execute(
        """SELECT e.codigo AS edicao, r.nome, c.codigo AS curso_codigo, c.nome AS curso_nome,
                  c.turno, c.campus, r.objetivas, r.redacao, r.final, r.ausente, r.empate,
                  r.clas, r.situacao_raw, r.resultado, r.opcao, r.cota, r.cota_origem,
                  r.nota_e3, r.nota_e2, r.nota_e1
           FROM resultado r JOIN curso c ON c.id = r.curso_id
                JOIN edicao e ON e.id = c.edicao_id
           WHERE r.inscricao = ? AND e.tipo = 'PAS'
           ORDER BY r.opcao, c.codigo""", (inscricao,)):
        g = grupos.get(r["edicao"])
        if g is None:
            g = grupos[r["edicao"]] = Etapa3Pas(
                r["edicao"], r["nome"], r["nota_e3"], r["nota_e2"], r["nota_e1"], [])
        g.opcoes.append(Opcao(
            r["curso_codigo"], r["curso_nome"], r["turno"], r["campus"], r["objetivas"],
            r["redacao"], r["final"], bool(r["ausente"]), bool(r["empate"]), r["clas"],
            r["situacao_raw"], r["resultado"], r["opcao"], r["cota"], r["cota_origem"]))
    etapas3 = sorted(grupos.values(), key=lambda g: ordem_da_edicao(g.edicao))
    # o nome é o da etapa mais recente: (edição, etapa)
    nomes = [(ordem_da_edicao(e.edicao), e.etapa, e.nome) for e in etapas12]
    nomes += [(ordem_da_edicao(g.edicao), 3, g.nome) for g in etapas3]
    return TurmaPas(inscricao, nota, max(nomes)[2], etapas12, etapas3)


def expandir_pas(conn: sqlite3.Connection, acertos: list[Acerto]) -> list[TurmaPas]:
    """Turmas do PAS (agrupadas por inscrição, nunca por nome) de cada acerto.

    Uma inscrição achada por mais de uma grafia entra uma vez, com a melhor nota.
    """
    melhor: dict[str, float] = {}
    for acerto in acertos:
        rows = conn.execute(
            """SELECT inscricao FROM pas_etapa WHERE nome_norm = ?
               UNION
               SELECT r.inscricao FROM resultado r JOIN curso c ON c.id = r.curso_id
                      JOIN edicao e ON e.id = c.edicao_id
               WHERE r.nome_norm = ? AND e.tipo = 'PAS'""",
            (acerto.nome_norm, acerto.nome_norm),
        ).fetchall()
        for r in rows:
            melhor[r[0]] = max(melhor.get(r[0], 0.0), acerto.nota)
    return [_turma(conn, insc, nota) for insc, nota in melhor.items()]


@dataclass
class RespostaConsulta:
    candidatos: list[Candidato | TurmaPas]
    motivo: str | None = None


def consultar(conn: sqlite3.Connection, indice: Indice, consulta: str) -> RespostaConsulta:
    """A proximidade escolhe quem entra no limite; a edição mais recente vem primeiro.

    O vestibular e o PAS entram na mesma ordenação: a turma do PAS vale pela edição
    mais recente em que aparece.
    """
    resp = indice.buscar(consulta)
    if resp.motivo:
        return RespostaConsulta([], resp.motivo)
    itens: list[Candidato | TurmaPas] = [
        *expandir(conn, resp.acertos), *expandir_pas(conn, resp.acertos)]
    itens.sort(key=lambda c: (
        tuple(-x for x in ordem_da_edicao(c.edicao)), -c.nota, c.nome, c.inscricao))
    return RespostaConsulta(itens)
