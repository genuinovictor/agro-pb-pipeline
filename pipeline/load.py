"""Carga: grava as tabelas tratadas em um banco SQLite e cria as views analíticas."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from . import config

SCHEMA = """
DROP VIEW IF EXISTS vw_ranking_lavouras;
DROP VIEW IF EXISTS vw_evolucao_valor;
DROP VIEW IF EXISTS vw_top_municipios;
DROP TABLE IF EXISTS fato_lavoura_uf;
DROP TABLE IF EXISTS fato_municipio;
DROP TABLE IF EXISTS dim_produto;
DROP TABLE IF EXISTS dim_municipio;

CREATE TABLE dim_produto (
    cod_produto INTEGER PRIMARY KEY,
    produto     TEXT NOT NULL
);

CREATE TABLE dim_municipio (
    cod_ibge  INTEGER PRIMARY KEY,
    municipio TEXT NOT NULL
);

CREATE TABLE fato_lavoura_uf (
    ano              INTEGER NOT NULL,
    cod_produto      INTEGER NOT NULL REFERENCES dim_produto (cod_produto),
    producao_t       REAL,
    valor_mil_reais  REAL,
    area_colhida_ha  REAL,
    rendimento_kg_ha REAL,
    PRIMARY KEY (ano, cod_produto)
);

CREATE TABLE fato_municipio (
    ano             INTEGER NOT NULL,
    cod_ibge        INTEGER NOT NULL REFERENCES dim_municipio (cod_ibge),
    valor_mil_reais REAL,
    area_colhida_ha REAL,
    PRIMARY KEY (ano, cod_ibge)
);
"""


def carregar(lavouras: pd.DataFrame, municipios: pd.DataFrame, db_path: Path = config.DB_PATH) -> Path:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as con:
        con.executescript(SCHEMA)
        lavouras[["cod_produto", "produto"]].drop_duplicates().to_sql("dim_produto", con, if_exists="append", index=False)
        municipios[["cod_ibge", "municipio"]].drop_duplicates("cod_ibge").to_sql("dim_municipio", con, if_exists="append", index=False)
        lavouras.drop(columns="produto").to_sql("fato_lavoura_uf", con, if_exists="append", index=False)
        municipios[["ano", "cod_ibge", "valor_mil_reais", "area_colhida_ha"]].to_sql(
            "fato_municipio", con, if_exists="append", index=False
        )
        con.executescript((config.SQL_DIR / "views.sql").read_text(encoding="utf-8"))
    return db_path


def consultar(sql: str, db_path: Path = config.DB_PATH, params: tuple = ()) -> pd.DataFrame:
    with sqlite3.connect(db_path) as con:
        return pd.read_sql_query(sql, con, params=params)
