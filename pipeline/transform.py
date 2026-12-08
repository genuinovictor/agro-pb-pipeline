"""Transformação: converte o formato da SIDRA em tabelas limpas e tipadas."""

from __future__ import annotations

import pandas as pd

from . import config

# Símbolos usados pelo IBGE para valores ausentes ou sigilosos
AUSENTES = {"-", "..", "...", "X"}


class QualidadeDadosError(ValueError):
    """Erro levantado quando uma regra de qualidade de dados é violada."""


def _numero(serie: pd.Series) -> pd.Series:
    return pd.to_numeric(serie.where(~serie.isin(AUSENTES)), errors="coerce")


def transformar_lavouras(registros: list[dict]) -> pd.DataFrame:
    """Uma linha por (ano, lavoura) com as quatro métricas em colunas."""
    df = pd.DataFrame(registros)
    df = df[df["D2C"].isin(config.VARIAVEIS)]
    df = df.assign(
        ano=df["D3C"].astype(int),
        cod_produto=df["D4C"].astype(int),
        produto=df["D4N"].str.replace("*", "", regex=False).str.strip(),
        metrica=df["D2C"].map(config.VARIAVEIS),
        valor=_numero(df["V"]),
    )
    largo = (
        df.pivot(index=["ano", "cod_produto", "produto"], columns="metrica", values="valor")
        .reset_index()
        .rename_axis(columns=None)
    )
    for coluna in config.VARIAVEIS.values():
        if coluna not in largo:
            largo[coluna] = pd.NA
    largo = largo[["ano", "cod_produto", "produto", *config.VARIAVEIS.values()]]
    validar_lavouras(largo)
    return largo.sort_values(["ano", "produto"]).reset_index(drop=True)


def transformar_municipios(registros: list[dict]) -> pd.DataFrame:
    """Uma linha por (ano, município) com valor e área total das lavouras."""
    df = pd.DataFrame(registros)
    df = df.assign(
        ano=df["D3C"].astype(int),
        cod_ibge=df["D1C"].astype(int),
        municipio=df["D1N"].str.replace(r"\s*-\s*PB$", "", regex=True).str.strip(),
        metrica=df["D2C"].map(config.VARIAVEIS),
        valor=_numero(df["V"]),
    )
    largo = (
        df.pivot(index=["ano", "cod_ibge", "municipio"], columns="metrica", values="valor")
        .reset_index()
        .rename_axis(columns=None)
    )
    for coluna in ("valor_mil_reais", "area_colhida_ha"):
        if coluna not in largo:
            largo[coluna] = pd.NA
    validar_municipios(largo)
    return largo.sort_values(["ano", "municipio"]).reset_index(drop=True)


def validar_lavouras(df: pd.DataFrame) -> None:
    if df.duplicated(["ano", "cod_produto"]).any():
        raise QualidadeDadosError("Lavouras duplicadas no mesmo ano")
    metricas = df[list(config.VARIAVEIS.values())]
    if (metricas.fillna(0) < 0).any().any():
        raise QualidadeDadosError("Valores negativos nas métricas de lavouras")


def validar_municipios(df: pd.DataFrame) -> None:
    if df.duplicated(["ano", "cod_ibge"]).any():
        raise QualidadeDadosError("Municípios duplicados no mesmo ano")
    if not df["cod_ibge"].astype(str).str.startswith(str(config.UF_PARAIBA)).all():
        raise QualidadeDadosError("Município fora da Paraíba")
    if (df[["valor_mil_reais", "area_colhida_ha"]].fillna(0) < 0).any().any():
        raise QualidadeDadosError("Valores negativos nas métricas municipais")
