"""Interpretação dos PDFs do PAS (Etapas 1, 2 e 3) e gravação de uma edição.

O PAS publica quatro layouts de linha, reconhecidos pelos títulos de coluna de cada
página (conjunto fechado: título desconhecido interrompe a edição):

- E12 por matéria (2023/2024): CONH.GERAIS LIN.PORT LIN.ESTR RED TOTAL
- E12 por objetivas (2025):    OBJETIVAS RED TOTAL
- E3 por matéria (2023/2024):  5 matérias, RED, E3, E2, E1, FINAL
- E3 por objetivas (2025):     OBJETIVAS, RED, E3, E2, E1, FINAL

Todos são reduzidos a objetivas, redação e total. A aritmética publicada é conferida
em cada linha.
"""
from __future__ import annotations

import json
import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

from .config import Edicao
from .extracao import (
    Candidato,
    Curso,
    ExtracaoErro,
    Repetida,
    Situacao,
    acrescentar_candidato,
    interpretar_curso,
    interpretar_situacao,
    interpretar_vagas,
    texto_do_pdf,
)
from .normaliza import normalizar

TOLERANCIA = 0.05 + 1e-9  # uma casa decimal de arredondamento

_NOTA = r"(?:AUS|\d+\.\d)"
_RE_INICIO = re.compile(r"^\s*\d{9}-\d\b")
_RE_TITULO = re.compile(r"RESULTADO DO PAS-UEM (\d{4})(?: - ETAPA (\d))?\s*$")


def _norm(texto: str) -> str:
    return " ".join(texto.split())


# ---------------------------------------------------------------- layouts


@dataclass(frozen=True)
class Layout:
    nome: str            # e12-materia | e12-objetivas | e3-materia | e3-objetivas
    materias: tuple[str, ...] = ()

    @property
    def etapa3(self) -> bool:
        return self.nome.startswith("e3")

    @property
    def n_numeros(self) -> int:
        return {"e12-materia": 5, "e12-objetivas": 3,
                "e3-materia": 10, "e3-objetivas": 6}[self.nome]


_MAT = r"[A-Z]{2,4}"
_CAB_E3 = r"RED \(PESO 2\) \(PESO 2\) \(PESO 1\) ESCORE FINAL CLAS SITUAÇÃO"
_LAYOUTS: tuple[tuple[str, re.Pattern, str], ...] = (
    ("CONH. LIN. LIN. TOTAL", re.compile(
        r"^INSCRIÇÃO NOME DO CANDIDATO GERAIS PORT ESTR RED ETAPA ([12]) SITUAÇÃO$"),
     "e12-materia"),
    ("QUESTÕES TOTAL", re.compile(
        r"^INSCRIÇÃO NOME DO CANDIDATO OBJETIVAS RED ETAPA ([12]) SITUAÇÃO$"),
     "e12-objetivas"),
    ("CONH. LIN. LIN. ETAPA 3 ETAPA 2 ETAPA 1", re.compile(
        rf"^INSCRIÇÃO NOME DO CANDIDATO GERAIS PORT ESTR ({_MAT}) ({_MAT}) {_CAB_E3}$"),
     "e3-materia"),
    ("QUESTÕES ETAPA 3 ETAPA 2 ETAPA 1", re.compile(
        rf"^INSCRIÇÃO NOME DO CANDIDATO OBJETIVAS {_CAB_E3}$"),
     "e3-objetivas"),
)


def reconhecer_layout(titulos: str, cabecalho: str) -> tuple[Layout, int | None]:
    """Layout e (nos layouts E12) a etapa declarada, pelas duas linhas de títulos."""
    t, c = _norm(titulos), _norm(cabecalho)
    for titulo, regex, nome in _LAYOUTS:
        if t != titulo:
            continue
        m = regex.match(c)
        if not m:
            continue
        if nome == "e12-materia":
            return Layout(nome, ("conh_gerais", "lin_port", "lin_estr")), int(m.group(1))
        if nome == "e12-objetivas":
            return Layout(nome), int(m.group(1))
        if nome == "e3-materia":
            return Layout(nome, ("conh_gerais", "lin_port", "lin_estr",
                                 m.group(1).lower(), m.group(2).lower())), None
        return Layout(nome), None
    raise ExtracaoErro(f"títulos de coluna desconhecidos: {t!r} / {c!r}")


# ------------------------------------------------------------------ linhas


@dataclass
class LinhaEtapa:
    """Uma linha das Etapas 1 e 2."""
    inscricao: str
    nome: str
    objetivas: float | None
    redacao: float | None
    total: float | None
    ausente: bool
    situacao_raw: str
    materias: dict[str, float] | None


@dataclass
class CandidatoPas(Candidato):
    """Uma linha da Etapa 3: o candidato do vestibular mais as notas por etapa."""
    nota_e3: float | None = None
    nota_e2: float | None = None
    nota_e1: float | None = None
    materias: dict[str, float] | None = None


def _num(s: str) -> float | None:
    return None if s == "AUS" else float(s)


def _perto(a: float, b: float) -> bool:
    return abs(a - b) <= TOLERANCIA


def _separar(linha: str, layout: Layout, cauda: str) -> re.Match:
    """Inscrição, nome (até a sequência final de N números) e a cauda de cada layout."""
    n = layout.n_numeros
    regex = re.compile(rf"^\s*(\d{{9}}-\d)\s+(\S.*?)((?:\s+{_NOTA}){{{n}}}){cauda}$")
    m = regex.match(linha.rstrip())
    if not m:
        raise ExtracaoErro(f"linha de candidato não reconhecida: {linha.strip()!r}")
    return m


def interpretar_linha_e12(linha: str, layout: Layout) -> LinhaEtapa:
    m = _separar(linha, layout, r"\s+(CLASSIFICADO|AUSENTE)")
    insc, nome, numeros, situacao = m.groups()
    tokens = numeros.split()
    ausente = situacao == "AUSENTE"
    corpo, total_tok = tokens[:-1], tokens[-1]  # o total é a última coluna numérica
    if ausente != any(t == "AUS" for t in corpo) or (
        ausente and not all(t == "AUS" for t in corpo)
    ):
        raise ExtracaoErro(f"ausência incoerente com a situação: {linha.strip()!r}")
    if ausente:
        return LinhaEtapa(insc, nome, None, None, None, True, situacao, None)
    if total_tok == "AUS":
        raise ExtracaoErro(f"total ausente numa linha classificada: {linha.strip()!r}")
    valores = [float(t) for t in corpo]
    total = float(total_tok)
    if layout.nome == "e12-materia":
        materias = dict(zip(layout.materias, valores[:3]))
        objetivas, redacao = round(sum(valores[:3]), 1), valores[3]
    else:
        materias = None
        objetivas, redacao = valores
    if not _perto(objetivas + redacao, total):
        raise ExtracaoErro(
            f"objetivas + redação ≠ total da etapa ({objetivas} + {redacao} ≠ {total}): "
            f"{linha.strip()!r}"
        )
    return LinhaEtapa(insc, nome, objetivas, redacao, total, False, situacao, materias)


# ----------------------------------------------------------- situação (E3)

_COTA_AP = {"SOC": "social", "SOC.NEG": "social-negros", "NEG": "negros", "PCD": "pcd"}
_RE_AP_CT = re.compile(r"^AP\.CT\.([A-Z.]+)$")


def interpretar_situacao_pas(texto: str) -> Situacao:
    """Vocabulário da Etapa 3 do PAS: o de 2023/2024 e, se não for, o do vestibular."""
    raw = texto.strip()
    if raw == "APROVADO":
        return Situacao(raw, "aprovado", None, "universal")  # type: ignore[arg-type]
    if raw == "LISTA DE ESPERA":
        return Situacao(raw, "lista-espera", None, None)  # type: ignore[arg-type]
    m = _RE_AP_CT.match(raw)
    if m:
        cota = _COTA_AP.get(m.group(1))
        if cota is None:
            raise ExtracaoErro(f"cota desconhecida na situação {raw!r}")
        return Situacao(raw, "aprovado", None, cota)  # type: ignore[arg-type]
    return interpretar_situacao(raw)


def interpretar_linha_e3(linha: str, layout: Layout) -> CandidatoPas:
    m = _separar(linha, layout, r"(?:\s+(\*))?\s+(\d+)\s+(\S.*?)")
    insc, nome, numeros, marca, clas, sit = m.groups()
    valores = [float(t) if t != "AUS" else None for t in numeros.split()]
    if any(v is None for v in valores):
        raise ExtracaoErro(f"nota ausente na Etapa 3: {linha.strip()!r}")
    if layout.nome == "e3-materia":
        mats = valores[:5]
        materias = dict(zip(layout.materias, mats))
        objetivas = round(sum(mats), 1)
        redacao, e3, e2, e1, final = valores[5:]
    else:
        materias = None
        objetivas, redacao, e3, e2, e1, final = valores
    if not _perto(objetivas + redacao, e3):
        raise ExtracaoErro(
            f"objetivas + redação ≠ total da etapa ({objetivas} + {redacao} ≠ {e3}): "
            f"{linha.strip()!r}"
        )
    if not _perto(2 * e3 + 2 * e2 + e1, final):
        raise ExtracaoErro(
            f"escore final ≠ 2·E3 + 2·E2 + E1 ({final} ≠ {2 * e3 + 2 * e2 + e1:.1f}): "
            f"{linha.strip()!r}"
        )
    return CandidatoPas(
        inscricao=insc, nome=nome, objetivas=objetivas, redacao=redacao, final=final,
        ausente=False, empate=marca == "*", clas=int(clas),
        situacao=interpretar_situacao_pas(sit),
        nota_e3=e3, nota_e2=e2, nota_e1=e1, materias=materias,
    )


# ------------------------------------------------------------ arquivos


def _paginas_com_layout(texto: str, arquivo: str, ano: int):
    """Percorre as linhas devolvendo (página, linha, layout, etapa declarada)."""
    layout: Layout | None = None
    etapa_decl: int | None = None
    titulo_visto = False
    for pagina, conteudo in enumerate(texto.split("\f"), start=1):
        linhas = conteudo.splitlines()
        anterior = ""
        for linha in linhas:
            ctx = f"{arquivo}, página {pagina}"
            try:
                m = _RE_TITULO.search(linha)
                if m:
                    if int(m.group(1)) != ano:
                        raise ExtracaoErro(f"título de outra edição: {linha.strip()!r}")
                    titulo_visto = True
                    etapa_decl = int(m.group(2)) if m.group(2) else None
                elif linha.strip().startswith("INSCRIÇÃO"):
                    layout, etapa_col = reconhecer_layout(anterior, linha)
                    if etapa_col is not None and etapa_decl not in (None, etapa_col):
                        raise ExtracaoErro("etapa dos títulos diverge do título do PDF")
                    if etapa_col is not None and etapa_decl is None:
                        raise ExtracaoErro("título do PDF sem a etapa")
                    yield pagina, linha, None, etapa_decl
                elif _RE_INICIO.match(linha):
                    if layout is None:
                        raise ExtracaoErro("candidato antes da linha de títulos de coluna")
                    yield pagina, linha, layout, etapa_decl
                else:
                    yield pagina, linha, None, etapa_decl
            except ExtracaoErro as exc:
                raise ExtracaoErro(f"{ctx}: {exc}") from None
            if linha.strip():
                anterior = linha
    if not titulo_visto:
        raise ExtracaoErro(f"{arquivo}: título do PDF não encontrado")


def interpretar_etapa12(texto: str, arquivo: str, etapa: int, ano: int) -> list[LinhaEtapa]:
    """Todas as linhas de um PDF das Etapas 1 ou 2."""
    saida: list[LinhaEtapa] = []
    vistas: set[str] = set()
    for pagina, linha, layout, decl in _paginas_com_layout(texto, arquivo, ano):
        if layout is None:
            continue
        try:
            if layout.etapa3:
                raise ExtracaoErro("layout da Etapa 3 num PDF das Etapas 1 e 2")
            if decl != etapa:
                raise ExtracaoErro(f"o PDF é da etapa {decl}, não da {etapa}")
            nova = interpretar_linha_e12(linha, layout)
            # sem classificação nem caso conhecido: nenhuma repetição é tolerada
            if nova.inscricao in vistas:
                raise ExtracaoErro(f"inscrição {nova.inscricao} repetida")
            vistas.add(nova.inscricao)
            saida.append(nova)
        except ExtracaoErro as exc:
            raise ExtracaoErro(f"{arquivo}, página {pagina}: {exc}") from None
    if not saida:
        raise ExtracaoErro(f"{arquivo}: nenhum candidato encontrado")
    return saida


@dataclass
class ListaCursoPas:
    curso: Curso
    candidatos: list[CandidatoPas]
    repetidas: list[Repetida] = field(default_factory=list)


_RE_CURSO_VAGAS = re.compile(r"^(CURSO:.*?)\s+\(VAGAS:\s*(\d+)\)\s*$")


def interpretar_cabecalho_curso(linha: str) -> Curso:
    """Cabeçalho do curso, com ``(VAGAS: N)`` na mesma linha ou sem ele."""
    m = _RE_CURSO_VAGAS.match(linha)
    if not m:
        return interpretar_curso(linha)
    curso = interpretar_curso(m.group(1))
    curso.vagas_total = int(m.group(2))
    return curso


def interpretar_texto_e3(texto: str, arquivo: str, ano: int) -> ListaCursoPas | None:
    """Lista de curso da Etapa 3. ``None`` quando não há cabeçalho nem candidato."""
    curso: Curso | None = None
    vistos: dict[str, CandidatoPas] = {}  # por inscrição, na ordem da lista
    repetidas: list[Repetida] = []
    for pagina, conteudo in enumerate(texto.split("\f"), start=1):
        layout: Layout | None = None
        anterior = ""
        for linha in conteudo.splitlines():
            try:
                m = _RE_TITULO.search(linha)
                if m:
                    if int(m.group(1)) != ano:
                        raise ExtracaoErro(f"título de outra edição: {linha.strip()!r}")
                    if m.group(2) not in (None, "3"):
                        raise ExtracaoErro(f"o PDF é da etapa {m.group(2)}, não da 3")
                elif linha.lstrip().startswith("CURSO:"):
                    novo = interpretar_cabecalho_curso(linha.strip())
                    if curso is None:
                        curso = novo
                        curso.arquivo = arquivo
                    elif (novo.codigo, novo.nome) != (curso.codigo, curso.nome):
                        raise ExtracaoErro("curso diferente no mesmo arquivo")
                elif linha.lstrip().startswith("VAGAS:"):
                    if curso is None:
                        raise ExtracaoErro("vagas antes do cabeçalho do curso")
                    curso.vagas_total, curso.vagas_cota = interpretar_vagas(linha.strip())
                elif linha.strip().startswith("INSCRIÇÃO"):
                    layout, _ = reconhecer_layout(anterior, linha)
                    if not layout.etapa3:
                        raise ExtracaoErro("layout das Etapas 1 e 2 numa lista da Etapa 3")
                elif _RE_INICIO.match(linha):
                    if curso is None:
                        raise ExtracaoErro("candidato antes do cabeçalho do curso")
                    if layout is None:
                        raise ExtracaoErro("candidato antes da linha de títulos de coluna")
                    acrescentar_candidato(
                        interpretar_linha_e3(linha, layout), vistos, repetidas, arquivo)
            except ExtracaoErro as exc:
                raise ExtracaoErro(f"{arquivo}, página {pagina}: {exc}") from None
            if linha.strip():
                anterior = linha
    if curso is None:
        if vistos:  # inalcançável: candidato exige curso
            raise ExtracaoErro(f"{arquivo}: candidatos sem cabeçalho de curso")
        return None
    return ListaCursoPas(curso, list(vistos.values()), repetidas)


# --------------------------------------------------------- verificações


def conferir_etapas_anteriores(
    listas: list[ListaCursoPas], conhecidas: dict[tuple[str, int], float]
) -> int:
    """Notas de E1/E2 citadas na E3 contra os totais já extraídos das etapas.

    ``conhecidas`` mapeia (inscrição, etapa) para o total. Devolve quantas notas foram
    conferidas; uma etapa ainda não extraída simplesmente não é conferida.
    """
    n = 0
    for lista in listas:
        for c in lista.candidatos:
            for etapa, citada in ((1, c.nota_e1), (2, c.nota_e2)):
                total = conhecidas.get((c.inscricao, etapa))
                if total is None:
                    continue
                n += 1
                if not _perto(total, citada):
                    raise ExtracaoErro(
                        f"{lista.curso.arquivo}: a nota da Etapa {etapa} de {c.inscricao} "
                        f"é {citada} na Etapa 3 e {total} no PDF da etapa"
                    )
    return n


# ----------------------------------------------------------- gravação


@dataclass
class RelatorioExtracaoPas:
    edicao: str
    cursos: int
    resultados: int          # linhas da Etapa 3
    etapa1: int = 0
    etapa2: int = 0
    conferencias: int = 0
    listas_vazias: list[str] = field(default_factory=list)
    repetidas: list[Repetida] = field(default_factory=list)


def _pdfs(pasta: Path) -> list[Path]:
    return sorted(pasta.glob("*.pdf")) if pasta.is_dir() else []


def extrair_edicao_pas(
    edicao: Edicao, conn: sqlite3.Connection, dir_cache: Path | None = None
) -> RelatorioExtracaoPas:
    """Lê as três etapas do cache e regrava a edição de forma atômica."""
    base = edicao.dir_cache(dir_cache)
    por_etapa = {n: _pdfs(base / f"etapa{n}") for n in (1, 2, 3)}
    for n, pdfs in por_etapa.items():
        if not pdfs:
            raise ExtracaoErro(
                f"nenhum PDF da Etapa {n} no cache de {edicao.id} ({base / f'etapa{n}'}); "
                "execute a coleta antes"
            )
    for n in (1, 2):
        if len(por_etapa[n]) != 1:
            raise ExtracaoErro(
                f"esperado um PDF na Etapa {n} de {edicao.id}, achados {len(por_etapa[n])}"
            )

    etapas12: dict[int, tuple[str, list[LinhaEtapa]]] = {}
    for n in (1, 2):
        pdf = por_etapa[n][0]
        etapas12[n] = (f"etapa{n}/{pdf.name}",
                       interpretar_etapa12(texto_do_pdf(pdf), pdf.name, n, edicao.ano))

    listas: list[ListaCursoPas] = []
    vazias: list[str] = []
    for pdf in por_etapa[3]:
        lista = interpretar_texto_e3(texto_do_pdf(pdf), pdf.name, edicao.ano)
        if lista is None:
            vazias.append(pdf.name)
        else:
            listas.append(lista)

    conhecidas: dict[tuple[str, int], float] = {
        (r["inscricao"], r["etapa"]): r["total"]
        for r in conn.execute(
            "SELECT p.inscricao, p.etapa, p.total FROM pas_etapa p"
            " JOIN edicao e ON e.id = p.edicao_id"
            " WHERE e.codigo != ? AND p.total IS NOT NULL", (edicao.id,))
    }
    for n, (_, linhas) in etapas12.items():
        for linha in linhas:
            if linha.total is not None:
                conhecidas[(linha.inscricao, n)] = linha.total
    conferencias = conferir_etapas_anteriores(listas, conhecidas)

    with conn:  # transação única: as três etapas, tudo ou nada
        conn.execute("DELETE FROM edicao WHERE codigo = ?", (edicao.id,))
        eid = conn.execute(
            "INSERT INTO edicao (codigo, tipo, ano, titulo) VALUES (?, ?, ?, ?)",
            (edicao.id, edicao.tipo, edicao.ano, edicao.titulo),
        ).lastrowid
        for n, (arquivo, linhas) in etapas12.items():
            conn.executemany(
                "INSERT INTO pas_etapa (edicao_id, etapa, inscricao, nome, nome_norm,"
                " objetivas, redacao, total, ausente, situacao_raw, materias, arquivo)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    (eid, n, k.inscricao, k.nome, normalizar(k.nome), k.objetivas, k.redacao,
                     k.total, int(k.ausente), k.situacao_raw,
                     json.dumps(k.materias) if k.materias else None, arquivo)
                    for k in linhas
                ],
            )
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
                " cota, cota_origem, nota_e3, nota_e2, nota_e1, materias)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    (cid, k.inscricao, k.nome, normalizar(k.nome), k.objetivas, k.redacao,
                     k.final, 0, int(k.empate), k.clas, k.situacao.raw, k.situacao.resultado,
                     k.situacao.opcao, k.situacao.cota, k.situacao.cota_origem,
                     k.nota_e3, k.nota_e2, k.nota_e1,
                     json.dumps(k.materias) if k.materias else None)
                    for k in lista.candidatos
                ],
            )
            total += len(lista.candidatos)
    return RelatorioExtracaoPas(
        edicao.id, len(listas), total, len(etapas12[1][1]), len(etapas12[2][1]),
        conferencias, vazias, [r for lista in listas for r in lista.repetidas],
    )
