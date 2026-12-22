"""Conversão do texto dos PDFs em registros de edição, curso e candidato."""
from __future__ import annotations

import json
import re
import sqlite3
import subprocess
from dataclasses import dataclass, field, replace
from pathlib import Path

from .config import Edicao
from .normaliza import normalizar


class ExtracaoErro(RuntimeError):
    """Linha ou situação que o interpretador não reconhece."""


# ---------------------------------------------------------------- curso

_RE_CURSO = re.compile(r"^CURSO:\s*(\d+)\s+-\s+(.*\S)\s*$")
_RE_NOME_TURNO = re.compile(r"^(.*\S)\s+\(([^()]+)\)$")
_RE_VAGAS = re.compile(r"^VAGAS:\s*(\d+)?\s*(?:\((.*)\))?\s*$")
_RE_VAGA_COTA = re.compile(r"([A-Za-z.]+?)\.?:\s*(\d+)")

_CHAVE_VAGA = {
    "UNIV": "universal",
    "CT.SOC": "social",
    "CT.SOC.NEG": "social-negros",
    "CT.NEG": "negros",
    "CT.PCD": "pcd",
}


@dataclass
class Curso:
    codigo: str
    nome: str
    turno: str
    campus: str
    vagas_total: int | None = None
    vagas_cota: dict[str, int] = field(default_factory=dict)
    arquivo: str = ""


def interpretar_curso(linha: str) -> Curso:
    m = _RE_CURSO.match(linha)
    if not m:
        raise ExtracaoErro(f"cabeçalho de curso não reconhecido: {linha!r}")
    codigo, resto = m.groups()
    m2 = _RE_NOME_TURNO.match(resto)
    if not m2:
        raise ExtracaoErro(f"curso sem turno e campus: {linha!r}")
    nome, turno_campus = m2.groups()
    # O hífen do nome do curso fica fora dos parênteses; dentro, o primeiro
    # hífen separa turno (que pode ser composto: "Vespertino e Noturno") do campus.
    turno, sep, campus = turno_campus.partition("-")
    if not sep or not turno.strip() or not campus.strip():
        raise ExtracaoErro(f"turno e campus não reconhecidos: {linha!r}")
    return Curso(codigo, nome.strip(), turno.strip(), campus.strip())


def interpretar_vagas(linha: str) -> tuple[int, dict[str, int]]:
    m = _RE_VAGAS.match(linha)
    if not m:
        raise ExtracaoErro(f"linha de vagas não reconhecida: {linha!r}")
    por_cota: dict[str, int] = {}
    for chave, n in _RE_VAGA_COTA.findall(m.group(2) or ""):
        nome = _CHAVE_VAGA.get(chave.upper().strip("."))
        if nome is None:
            raise ExtracaoErro(f"cota de vagas desconhecida {chave!r}: {linha!r}")
        por_cota[nome] = int(n)
    # o PAS 2024/2025 publica só as vagas por cota: o total é a soma delas
    if m.group(1) is None and not por_cota:
        raise ExtracaoErro(f"linha de vagas sem total nem cotas: {linha!r}")
    total = int(m.group(1)) if m.group(1) is not None else sum(por_cota.values())
    return total, por_cota


# ------------------------------------------------------------ situação

_COTAS = {
    "Univ": "universal",
    "Ct.Soc": "social",
    "Ct.Soc.Neg": "social-negros",
    "Ct.Neg": "negros",
    "Ct.PcD": "pcd",
}
_COTA_RE = "|".join(re.escape(c) for c in sorted(_COTAS, key=len, reverse=True))
# Origem da vaga: uma cota (``Ct.*``) ou a sobra da própria universal (``Ap.Univ``).
_ORIGENS = {**{k: v for k, v in _COTAS.items() if k.startswith("Ct.")}, "Ap.Univ": "universal"}
_RE_APROVADO = re.compile(
    rf"^(?:Ap\.)?({_COTA_RE})-(\d)(?:\*\*<-((?:Ct|Ap)\.[A-Za-z.]+))?$"
)
_RE_ESPERA = re.compile(rf"^L\.Espera (\d)a\. Op\. \(({_COTA_RE})\)$")


@dataclass
class Situacao:
    raw: str
    resultado: str
    opcao: int | None   # None: a Etapa 3 do PAS 2023/2024 não informa a opção
    cota: str | None    # None: lista de espera do PAS 2023/2024
    cota_origem: str | None = None


def interpretar_situacao(texto: str) -> Situacao:
    raw = texto.strip()
    m = _RE_APROVADO.match(raw)
    if m:
        cota, opcao, origem = m.groups()
        if origem is not None and origem not in _ORIGENS:
            raise ExtracaoErro(f"cota de origem desconhecida na situação {raw!r}")
        return Situacao(raw, "aprovado", int(opcao), _COTAS[cota], _ORIGENS.get(origem))
    m = _RE_ESPERA.match(raw)
    if m:
        opcao, cota = m.groups()
        return Situacao(raw, "lista-espera", int(opcao), _COTAS[cota])
    raise ExtracaoErro(f"situação não reconhecida: {raw!r}")


# ----------------------------------------------------------- candidato

_NOTA = r"(AUS|\d+\.\d)"
_RE_INICIO_CANDIDATO = re.compile(r"^\d{5}-\d\b")
_RE_CANDIDATO = re.compile(
    rf"^(\d{{5}}-\d)\s+(\S.*?)\s+{_NOTA}\s+{_NOTA}\s+{_NOTA}"
    r"(?:\s*(\*))?\s+(\d+)\s+(\S.*?)\s*$"
)


@dataclass
class Candidato:
    inscricao: str
    nome: str
    objetivas: float | None
    redacao: float | None
    final: float | None
    ausente: bool
    empate: bool
    clas: int
    situacao: Situacao


def eh_linha_de_candidato(linha: str) -> bool:
    return bool(_RE_INICIO_CANDIDATO.match(linha))


def _nota(s: str) -> float | None:
    return None if s == "AUS" else float(s)


def interpretar_candidato(linha: str) -> Candidato:
    m = _RE_CANDIDATO.match(linha)
    if not m:
        raise ExtracaoErro(f"linha de candidato não reconhecida: {linha!r}")
    insc, nome, obj, red, fin, marca, clas, sit = m.groups()
    return Candidato(
        inscricao=insc,
        nome=nome,
        objetivas=_nota(obj),
        redacao=_nota(red),
        final=_nota(fin),
        ausente="AUS" in (obj, red, fin),
        empate=marca == "*",
        clas=int(clas),
        situacao=interpretar_situacao(sit),
    )


# -------------------------------------------------------------- arquivo


@dataclass(frozen=True)
class Repetida:
    """Linha ignorada por repetir outra da mesma lista em tudo menos na classificação."""
    arquivo: str
    inscricao: str
    clas_mantida: int
    clas_ignorada: int


def acrescentar_candidato(
    novo: Candidato, vistos: dict[str, Candidato], repetidas: list[Repetida], arquivo: str
) -> None:
    """Acrescenta a linha a ``vistos`` ou, se só a classificação difere, a ``repetidas``."""
    anterior = vistos.setdefault(novo.inscricao, novo)
    if anterior is novo:
        return
    if replace(novo, clas=anterior.clas) != anterior:
        raise ExtracaoErro(f"inscrição {novo.inscricao} repetida com dados diferentes")
    repetidas.append(Repetida(arquivo, novo.inscricao, anterior.clas, novo.clas))


@dataclass
class ListaCurso:
    curso: Curso
    candidatos: list[Candidato]
    repetidas: list[Repetida] = field(default_factory=list)


def interpretar_texto(texto: str, arquivo: str) -> ListaCurso:
    """Interpreta o texto (``pdftotext -layout``) de um PDF de curso."""
    curso: Curso | None = None
    vistos: dict[str, Candidato] = {}  # por inscrição, na ordem da lista
    repetidas: list[Repetida] = []
    for pagina, conteudo in enumerate(texto.split("\f"), start=1):
        for linha in conteudo.splitlines():
            ctx = f"{arquivo}, página {pagina}"
            try:
                if linha.startswith("CURSO:"):
                    novo = interpretar_curso(linha)
                    if curso is None:
                        curso = novo
                        curso.arquivo = arquivo
                    elif (novo.codigo, novo.nome) != (curso.codigo, curso.nome):
                        raise ExtracaoErro("curso diferente no mesmo arquivo")
                elif linha.startswith("VAGAS:"):
                    if curso is None:
                        raise ExtracaoErro("vagas antes do cabeçalho do curso")
                    curso.vagas_total, curso.vagas_cota = interpretar_vagas(linha)
                elif eh_linha_de_candidato(linha):
                    if curso is None:
                        raise ExtracaoErro("candidato antes do cabeçalho do curso")
                    acrescentar_candidato(
                        interpretar_candidato(linha), vistos, repetidas, arquivo)
            except ExtracaoErro as exc:
                raise ExtracaoErro(f"{ctx}: {exc}") from None
    if curso is None:
        raise ExtracaoErro(f"{arquivo}: nenhum cabeçalho de curso encontrado")
    return ListaCurso(curso, list(vistos.values()), repetidas)


def texto_do_pdf(caminho: Path) -> str:
    proc = subprocess.run(
        ["pdftotext", "-layout", str(caminho), "-"],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise ExtracaoErro(f"{caminho.name}: pdftotext falhou: {proc.stderr.decode(errors='replace')}")
    return proc.stdout.decode("utf-8")


# ----------------------------------------------------------- gravação


@dataclass
class RelatorioExtracao:
    edicao: str
    cursos: int
    resultados: int
    repetidas: list[Repetida] = field(default_factory=list)


def extrair_edicao(
    edicao: Edicao, conn: sqlite3.Connection, dir_cache: Path | None = None
) -> RelatorioExtracao:
    """Lê todos os PDFs do cache e regrava a edição de forma atômica.

    Qualquer erro de interpretação interrompe antes de tocar no banco.
    """
    if edicao.eh_pas:
        from .extracao_pas import extrair_edicao_pas
        return extrair_edicao_pas(edicao, conn, dir_cache)
    pasta = edicao.dir_cache(dir_cache)
    pdfs = sorted(pasta.glob("*.pdf")) if pasta.is_dir() else []
    if not pdfs:
        raise ExtracaoErro(
            f"nenhum PDF no cache de {edicao.id} ({pasta}); execute a coleta antes"
        )
    listas = [interpretar_texto(texto_do_pdf(p), p.name) for p in pdfs]

    with conn:  # transação única: tudo ou nada
        conn.execute("DELETE FROM edicao WHERE codigo = ?", (edicao.id,))
        eid = conn.execute(
            "INSERT INTO edicao (codigo, tipo, ano, titulo) VALUES (?, ?, ?, ?)",
            (edicao.id, edicao.tipo, edicao.ano, edicao.titulo),
        ).lastrowid
        total = 0
        for lista in listas:
            c = lista.curso
            cid = conn.execute(
                "INSERT INTO curso (edicao_id, codigo, nome, turno, campus, vagas_total,"
                " vagas_cota, arquivo) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (eid, c.codigo, c.nome, c.turno, c.campus, c.vagas_total,
                 json.dumps(c.vagas_cota), c.arquivo),
            ).lastrowid
            conn.executemany(
                "INSERT INTO resultado (curso_id, inscricao, nome, nome_norm, objetivas,"
                " redacao, final, ausente, empate, clas, situacao_raw, resultado, opcao,"
                " cota, cota_origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    (cid, k.inscricao, k.nome, normalizar(k.nome), k.objetivas, k.redacao,
                     k.final, int(k.ausente), int(k.empate), k.clas, k.situacao.raw,
                     k.situacao.resultado, k.situacao.opcao, k.situacao.cota,
                     k.situacao.cota_origem)
                    for k in lista.candidatos
                ],
            )
            total += len(lista.candidatos)
    repetidas = [r for lista in listas for r in lista.repetidas]
    return RelatorioExtracao(edicao.id, len(listas), total, repetidas)
