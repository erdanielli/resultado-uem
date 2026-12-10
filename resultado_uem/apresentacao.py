"""Texto legível da situação e serialização dos candidatos para a página."""
from __future__ import annotations

from dataclasses import asdict

from .busca import Candidato, Opcao, TurmaPas
from .config import edicao_por_id

COTA_TEXTO = {
    "universal": "concorrência universal",
    "social": "cota social",
    "social-negros": "cota social para negros",
    "negros": "cota para negros",
    "pcd": "cota para pessoa com deficiência (PcD)",
}

# rótulos curtos, para o selo e o chip de origem da página
COTA_ROTULO = {
    "universal": "Universal",
    "social": "Social",
    "social-negros": "Social·Negros",
    "negros": "Negros",
    "pcd": "PcD",
}


def situacao_texto(o: Opcao) -> str:
    """Frase da situação; opção e cota ausentes (PAS 2023/2024) simplesmente não aparecem."""
    if o.resultado == "aprovado":
        texto = "Aprovado"
        if o.opcao is not None:
            texto += f" em {o.opcao}ª opção"
    else:
        texto = "Em lista de espera"
        if o.opcao is not None:
            texto += f" na {o.opcao}ª opção"
    if o.cota is not None:
        texto += f" — {COTA_TEXTO.get(o.cota, o.cota)}"
    if o.cota_origem == "universal":
        texto += " (vaga não preenchida da concorrência universal)"
    elif o.cota_origem:
        texto += f" (vaga remanejada da {COTA_TEXTO.get(o.cota_origem, o.cota_origem)})"
    return texto


def _detalhe(o: Opcao) -> str:
    """Linha sob `Aprovado`/`Lista de espera`: opção e cota, só o que foi publicado."""
    if o.opcao is None:
        # sem opção a cota fica por extenso (`Cota social`), sem o selo curto
        texto = COTA_TEXTO.get(o.cota, o.cota) if o.cota else ""
        return texto[:1].upper() + texto[1:]
    partes = [f"{o.opcao}ª opção"]
    if o.cota is not None:
        partes.append(COTA_ROTULO.get(o.cota, o.cota))
    return " · ".join(partes)


def opcao_para_dict(o: Opcao) -> dict:
    return {
        "opcao": o.opcao,
        "curso": o.curso_nome,
        "turno": o.turno,
        "campus": o.campus,
        "objetivas": o.objetivas,
        "redacao": o.redacao,
        "final": o.final,
        "ausente": o.ausente,
        "empate": o.empate,
        "clas": o.clas,
        "resultado": o.resultado,
        "situacao": situacao_texto(o),
        "detalhe": _detalhe(o),
        "cota_rotulo": COTA_ROTULO.get(o.cota, o.cota) if o.cota else None,
        "origem_rotulo": COTA_ROTULO.get(o.cota_origem, o.cota_origem)
        if o.cota_origem else None,
    }


def candidato_para_dict(c: Candidato) -> dict:
    return {
        "tipo": "vestibular",
        "edicao": c.edicao,
        "edicao_titulo": edicao_por_id(c.edicao).titulo,
        "edicao_rotulo": edicao_por_id(c.edicao).rotulo,
        "inscricao": c.inscricao,
        "nome": c.nome,
        "opcoes": [opcao_para_dict(o) for o in c.opcoes],
    }


def rotulo_pas(codigos: list[str]) -> str:
    """`PAS 2025`, ou `PAS 2023–2025` quando há mais de um ano."""
    anos = sorted({edicao_por_id(c).ano for c in codigos})
    return f"PAS {anos[0]}" if len(anos) == 1 else f"PAS {anos[0]}–{anos[-1]}"


def turma_para_dict(t: TurmaPas) -> dict:
    etapas: list[dict] = []
    e3 = t.etapas3[-1] if t.etapas3 else None  # a mais recente
    citadas = {1: e3.nota_e1, 2: e3.nota_e2} if e3 else {}
    for n in (1, 2):
        linhas = sorted((e for e in t.etapas12 if e.etapa == n),
                        key=lambda e: edicao_por_id(e.edicao).ordem)
        if linhas:
            e = linhas[-1]
            etapas.append({"etapa": n, "ano": edicao_por_id(e.edicao).ano,
                           "objetivas": e.objetivas, "redacao": e.redacao,
                           "total": e.total, "ausente": e.ausente})
        elif citadas.get(n) is not None:
            # só a Etapa 3 a cita: o total vem dela, sem objetivas, redação nem ano
            etapas.append({"etapa": n, "ano": None, "objetivas": None, "redacao": None,
                           "total": citadas[n], "ausente": False})
    if e3 is not None:
        primeira = e3.opcoes[0]
        etapas.append({"etapa": 3, "ano": edicao_por_id(e3.edicao).ano,
                       "objetivas": primeira.objetivas, "redacao": primeira.redacao,
                       "total": e3.nota_e3, "ausente": False, "final": primeira.final,
                       "opcoes": [opcao_para_dict(o) for o in e3.opcoes]})
    return {
        "tipo": "pas",
        "inscricao": t.inscricao,
        "nome": t.nome,
        "rotulo": rotulo_pas(t.edicoes),
        "rotulo_extenso": "Programa de Avaliação Seriada",
        "etapas": etapas,
    }


def item_para_dict(item: Candidato | TurmaPas) -> dict:
    return turma_para_dict(item) if isinstance(item, TurmaPas) else candidato_para_dict(item)
