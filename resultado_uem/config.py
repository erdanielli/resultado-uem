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
        if self.tipo == "PAS":
            return f"PAS {self.ano}"
        nome = {"INV": "Inverno", "VER": "Verão"}.get(self.tipo, self.tipo)
        return f"{nome} {self.ano}"

    @property
    def rotulo(self) -> str:
        """Forma curta da página: ``01/AAAA`` (Inverno) ou ``02/AAAA`` (Verão)."""
        return f"{'01' if self.tipo == 'INV' else '02'}/{self.ano}"

    @property
    def eh_pas(self) -> bool:
        return self.tipo == "PAS"

    @property
    def url_indice(self) -> str:
        """Página de índice da edição (a do PAS lista as Etapas 1 e 2)."""
        return f"{URL_BASE}/{self.id}/"

    @property
    def url_listao(self) -> str:
        return f"{URL_BASE}/{self.id}/listao.html"

    def url_lista(self, arquivo: str) -> str:
        return f"{URL_BASE}/{self.id}/{arquivo}"

    def dir_cache(self, base: Path | None = None) -> Path:
        return (base or DIR_CACHE) / self.id


    @property
    def ordem(self) -> tuple[int, int]:
        """Posição cronológica: por ano, Inverno, depois Verão, depois PAS."""
        return (self.ano, {"INV": 0, "VER": 1, "PAS": 2}.get(self.tipo, 0))


INVERNO_2026 = Edicao("INV", 2026)

# Edições suportadas, da mais antiga para a mais recente. Uma edição nova entra
# aqui à mão (ver design: não há sondagem do site).
CATALOGO: tuple[Edicao, ...] = tuple(
    sorted(
        (
            Edicao("INV", 2023), Edicao("VER", 2023),
            Edicao("INV", 2024), Edicao("VER", 2024),
            Edicao("INV", 2025), Edicao("VER", 2025),
            INVERNO_2026, Edicao("VER", 2026),
            Edicao("PAS", 2023), Edicao("PAS", 2024), Edicao("PAS", 2025), Edicao("PAS", 2026),
        ),
        key=lambda e: e.ordem,
    )
)


def ordem_da_edicao(codigo: str) -> tuple[int, int]:
    """Chave de ordenação cronológica de um código como ``VER_2025``."""
    tipo, _, ano = codigo.partition("_")
    return Edicao(tipo.upper(), int(ano)).ordem if ano.isdigit() else (0, 0)


def edicao_por_id(texto: str) -> Edicao:
    tipo, _, ano = texto.partition("_")
    if not tipo or not ano.isdigit():
        raise ValueError(f"edição inválida: {texto!r} (esperado algo como INV_2026)")
    return Edicao(tipo.upper(), int(ano))
