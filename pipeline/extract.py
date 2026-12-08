"""Extração: baixa os dados brutos da API SIDRA do IBGE.

Os arquivos são gravados sem alteração em ``data/raw``. Se a API estiver fora
do ar, o pipeline segue com o último snapshot salvo (modo offline).
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path

import requests

from . import config

log = logging.getLogger(__name__)


def baixar(caminho: str, tentativas: int = 3, timeout: int = 60) -> list[dict]:
    """Consulta a API SIDRA com retentativas e backoff exponencial."""
    url = config.SIDRA_BASE + caminho
    for tentativa in range(1, tentativas + 1):
        try:
            resp = requests.get(url, timeout=timeout, headers={"Accept": "application/json"})
            resp.raise_for_status()
            dados = resp.json()
            if not isinstance(dados, list) or not dados:
                raise ValueError("Resposta vazia ou em formato inesperado")
            return dados
        except (requests.RequestException, ValueError) as erro:
            espera = 2**tentativa
            log.warning("Tentativa %s/%s falhou (%s). Nova tentativa em %ss.", tentativa, tentativas, erro, espera)
            if tentativa == tentativas:
                raise
            time.sleep(espera)
    raise RuntimeError("inalcançável")


def extrair(offline: bool = False, destino: Path = config.RAW_DIR) -> dict[str, Path]:
    """Garante que todos os arquivos brutos existam em ``destino``."""
    destino.mkdir(parents=True, exist_ok=True)
    arquivos: dict[str, Path] = {}
    for nome, caminho in config.FONTES.items():
        arquivo = destino / nome
        if not offline:
            try:
                dados = baixar(caminho)
                arquivo.write_text(json.dumps(dados, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
                log.info("Baixado %s (%s registros)", nome, len(dados))
            except Exception as erro:  # noqa: BLE001 - qualquer falha cai no snapshot
                log.warning("API indisponível para %s (%s). Usando snapshot local.", nome, erro)
        if not arquivo.exists():
            raise FileNotFoundError(f"Sem dados para {nome}: rode sem --offline com acesso à internet.")
        arquivos[nome] = arquivo
    return arquivos


def ler_json(arquivo: Path) -> list[dict]:
    return json.loads(arquivo.read_text(encoding="utf-8"))
