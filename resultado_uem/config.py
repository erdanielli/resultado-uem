"""Caminhos e constantes do projeto."""
from __future__ import annotations

import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Tudo que é reconstruível fica em `dados/`, fora do controle de versão.
DIR_DADOS = Path(os.environ.get("RESULTADO_UEM_DADOS", RAIZ / "dados"))
DIR_CACHE = DIR_DADOS / "cache"
CAMINHO_BANCO = DIR_DADOS / "resultado.sqlite"

URL_BASE = "https://vestibular.uem.br/resultado"


class Edicao:
    """Uma edição do vestibular, p. ex. ``INV_2026``."""

    def __init__(self, tipo: str, ano: int) -> None:
        self.tipo = tipo
        self.ano = ano

    @property
    def id(self) -> str:
        return f"{self.tipo}_{self.ano}"

    @property
    def titulo(self) -> str:
        nome = {"INV": "Inverno", "VER": "Verão"}.get(self.tipo, self.tipo)
        return f"{nome} {self.ano}"

    @property
    def url_listao(self) -> str:
        return f"{URL_BASE}/{self.id}/listao.html"

    def url_lista(self, arquivo: str) -> str:
        return f"{URL_BASE}/{self.id}/{arquivo}"

    def dir_cache(self, base: Path | None = None) -> Path:
        return (base or DIR_CACHE) / self.id


INVERNO_2026 = Edicao("INV", 2026)


def edicao_por_id(texto: str) -> Edicao:
    tipo, _, ano = texto.partition("_")
    if not tipo or not ano.isdigit():
        raise ValueError(f"edição inválida: {texto!r} (esperado algo como INV_2026)")
    return Edicao(tipo.upper(), int(ano))
