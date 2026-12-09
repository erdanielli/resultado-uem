"""Esquema SQLite e conexão."""
from __future__ import annotations

import sqlite3
from pathlib import Path

ESQUEMA = """
CREATE TABLE IF NOT EXISTS edicao (
    id      INTEGER PRIMARY KEY,
    codigo  TEXT NOT NULL UNIQUE,       -- INV_2026
    tipo    TEXT NOT NULL,              -- INV
    ano     INTEGER NOT NULL,
    titulo  TEXT NOT NULL               -- Inverno 2026
);
CREATE TABLE IF NOT EXISTS curso (
    id           INTEGER PRIMARY KEY,
    edicao_id    INTEGER NOT NULL REFERENCES edicao(id) ON DELETE CASCADE,
    codigo       TEXT NOT NULL,
    nome         TEXT NOT NULL,
    turno        TEXT NOT NULL,
    campus       TEXT NOT NULL,
    vagas_total  INTEGER,
    vagas_cota   TEXT,                  -- JSON: {"univ": 17, "soc": 3, ...}
    arquivo      TEXT NOT NULL,
    UNIQUE (edicao_id, codigo)
);
CREATE TABLE IF NOT EXISTS resultado (
    id            INTEGER PRIMARY KEY,
    curso_id      INTEGER NOT NULL REFERENCES curso(id) ON DELETE CASCADE,
    inscricao     TEXT NOT NULL,
    nome          TEXT NOT NULL,
    nome_norm     TEXT NOT NULL,
    objetivas     REAL,
    redacao       REAL,
    final         REAL,
    ausente       INTEGER NOT NULL DEFAULT 0,
    empate        INTEGER NOT NULL DEFAULT 0,
    clas          INTEGER NOT NULL,
    situacao_raw  TEXT NOT NULL,
    resultado     TEXT NOT NULL,        -- aprovado | lista-espera
    opcao         INTEGER NOT NULL,
    cota          TEXT NOT NULL,        -- universal | social | social-negros | negros | pcd
    cota_origem   TEXT,
    UNIQUE (curso_id, inscricao)
);
CREATE INDEX IF NOT EXISTS resultado_inscricao ON resultado (inscricao);
CREATE INDEX IF NOT EXISTS resultado_nome_norm ON resultado (nome_norm);
"""


def conectar(caminho: Path | str, compartilhada: bool = False) -> sqlite3.Connection:
    """``compartilhada``: usada por um servidor de thread única criado em outra thread."""
    if str(caminho) != ":memory:":
        Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(caminho, check_same_thread=not compartilhada)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(ESQUEMA)
    return conn
