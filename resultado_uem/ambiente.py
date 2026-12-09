"""Checagem dos requisitos externos."""
from __future__ import annotations

import shutil


class AmbienteInvalido(RuntimeError):
    pass


def checar_ambiente(path: str | None = None) -> None:
    """Falha com mensagem clara se o ``pdftotext`` (poppler) não está no PATH."""
    if shutil.which("pdftotext", path=path) is None:
        raise AmbienteInvalido(
            "o programa 'pdftotext' (pacote poppler-utils) não foi encontrado no PATH; "
            "instale-o, p. ex. 'sudo dnf install poppler-utils' ou "
            "'sudo apt install poppler-utils'"
        )
