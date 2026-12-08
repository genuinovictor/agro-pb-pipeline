"""Configurações centrais do pipeline."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "agro_pb.db"
IMG_DIR = ROOT / "docs" / "img"
SQL_DIR = ROOT / "sql"

SIDRA_BASE = "https://apisidra.ibge.gov.br/values"
TABELA_PAM = 5457  # Produção Agrícola Municipal: lavouras temporárias e permanentes
UF_PARAIBA = 25

# Dez lavouras de maior valor de produção na Paraíba em 2023 (IBGE/PAM)
LAVOURAS = {
    40106: "Cana-de-açúcar",
    40092: "Abacaxi",
    40136: "Banana (cacho)",
    40119: "Mandioca",
    40104: "Batata-doce",
    40112: "Feijão (em grão)",
    40145: "Coco-da-baía",
    40126: "Tomate",
    40261: "Mamão",
    40122: "Milho (em grão)",
}

# Código da variável SIDRA -> nome da coluna no modelo
VARIAVEIS = {
    "214": "producao_t",
    "215": "valor_mil_reais",
    "216": "area_colhida_ha",
    "112": "rendimento_kg_ha",
}

# Fontes: nome do arquivo bruto -> caminho da consulta na API SIDRA
FONTES = {
    "pam_pb_lavouras_2014_2023.json": (
        f"/t/{TABELA_PAM}/n3/{UF_PARAIBA}/v/214,215,216,112/p/2014-2023"
        f"/c782/{','.join(str(c) for c in LAVOURAS)}/h/n/f/a"
    ),
    "pam_pb_municipios_2019_2023.json": (
        f"/t/{TABELA_PAM}/n6/in%20n3%20{UF_PARAIBA}/v/215,216/p/2019-2023/c782/0/h/n/f/a"
    ),
}
