"""Ponto de entrada: ``python -m pipeline [--offline] [--sem-relatorio]``."""

from __future__ import annotations

import argparse
import logging
import time

from . import config
from .extract import extrair, ler_json
from .load import carregar
from .report import gerar_relatorio
from .transform import transformar_lavouras, transformar_municipios


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline ETL da produção agrícola da Paraíba (IBGE/PAM)")
    parser.add_argument("--offline", action="store_true", help="usa os snapshots em data/raw sem chamar a API")
    parser.add_argument("--sem-relatorio", action="store_true", help="não gera gráficos nem resumo")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(message)s", datefmt="%H:%M:%S")
    log = logging.getLogger("pipeline")
    inicio = time.perf_counter()

    log.info("1/4 Extração")
    arquivos = extrair(offline=args.offline)

    log.info("2/4 Transformação")
    lavouras = transformar_lavouras(ler_json(arquivos["pam_pb_lavouras_2014_2023.json"]))
    municipios = transformar_municipios(ler_json(arquivos["pam_pb_municipios_2019_2023.json"]))
    log.info("   %s linhas de lavouras | %s linhas de municípios", len(lavouras), len(municipios))

    log.info("3/4 Carga no SQLite (%s)", config.DB_PATH.relative_to(config.ROOT))
    carregar(lavouras, municipios)

    if not args.sem_relatorio:
        log.info("4/4 Relatório")
        resumo = gerar_relatorio()
        log.info("   Resumo em %s", resumo.relative_to(config.ROOT))

    log.info("Concluído em %.1fs", time.perf_counter() - inicio)


if __name__ == "__main__":
    main()
