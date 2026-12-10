"""Texto legível da situação e serialização dos candidatos para a página."""
from __future__ import annotations

from dataclasses import asdict

from .busca import Candidato, Opcao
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
    cota = COTA_TEXTO.get(o.cota, o.cota)
    if o.resultado == "aprovado":
        texto = f"Aprovado em {o.opcao}ª opção — {cota}"
    else:
        texto = f"Em lista de espera na {o.opcao}ª opção — {cota}"
    if o.cota_origem == "universal":
        texto += " (vaga não preenchida da concorrência universal)"
    elif o.cota_origem:
        texto += f" (vaga remanejada da {COTA_TEXTO.get(o.cota_origem, o.cota_origem)})"
    return texto


def candidato_para_dict(c: Candidato) -> dict:
    return {
        "edicao": c.edicao,
        "edicao_titulo": edicao_por_id(c.edicao).titulo,
        "edicao_rotulo": edicao_por_id(c.edicao).rotulo,
        "inscricao": c.inscricao,
        "nome": c.nome,
        "opcoes": [
            {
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
                "cota_rotulo": COTA_ROTULO.get(o.cota, o.cota),
                "origem_rotulo": COTA_ROTULO.get(o.cota_origem, o.cota_origem)
                if o.cota_origem else None,
            }
            for o in c.opcoes
        ],
    }
