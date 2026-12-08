import pandas as pd
import pytest

from pipeline import config
from pipeline.extract import ler_json
from pipeline.transform import QualidadeDadosError, transformar_lavouras, transformar_municipios


def registro(variavel, ano, produto_cod, produto, valor):
    return {"D2C": variavel, "D3C": str(ano), "D4C": str(produto_cod), "D4N": produto, "V": valor}


def test_pivota_metricas_em_colunas():
    dados = [registro(v, 2023, 40092, "Abacaxi*", "10") for v in config.VARIAVEIS]
    df = transformar_lavouras(dados)
    assert len(df) == 1
    assert df.loc[0, "produto"] == "Abacaxi"  # asterisco do IBGE removido
    assert set(config.VARIAVEIS.values()) <= set(df.columns)


def test_simbolos_do_ibge_viram_nulos():
    dados = [registro("214", 2023, 1, "X", "..."), registro("215", 2023, 1, "X", "-")]
    df = transformar_lavouras(dados)
    assert pd.isna(df.loc[0, "producao_t"])
    assert pd.isna(df.loc[0, "valor_mil_reais"])


def test_rejeita_valor_negativo():
    with pytest.raises(QualidadeDadosError):
        transformar_lavouras([registro("215", 2023, 1, "X", "-5")])


def test_rejeita_municipio_de_outra_uf():
    dados = [{"D1C": "2611606", "D1N": "Recife - PE", "D2C": "215", "D3C": "2023", "V": "10"}]
    with pytest.raises(QualidadeDadosError):
        transformar_municipios(dados)


def test_snapshot_real_completo():
    lavouras = transformar_lavouras(ler_json(config.RAW_DIR / "pam_pb_lavouras_2014_2023.json"))
    municipios = transformar_municipios(ler_json(config.RAW_DIR / "pam_pb_municipios_2019_2023.json"))
    assert len(lavouras) == len(config.LAVOURAS) * 10
    assert municipios["cod_ibge"].nunique() == 223  # todos os municípios da Paraíba
    assert not municipios["municipio"].str.endswith("PB").any()
