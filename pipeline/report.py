"""Relatório: gera gráficos e um resumo em Markdown a partir do banco."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from . import config  # noqa: E402
from .load import consultar  # noqa: E402

AZUL = "#1E4D7B"
VERDE = "#2E8B57"
CINZA = "#6B7280"


def _estilo(ax, titulo: str, subtitulo: str) -> None:
    ax.set_title(titulo, loc="left", fontsize=14, fontweight="bold", color="#111827", pad=24)
    ax.text(0, 1.02, subtitulo, transform=ax.transAxes, fontsize=10, color=CINZA)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.spines["left"].set_color("#D1D5DB")
    ax.spines["bottom"].set_color("#D1D5DB")
    ax.tick_params(colors="#374151")
    ax.grid(axis="x", color="#E5E7EB", linewidth=0.8)
    ax.set_axisbelow(True)


def _milhoes(valor_mil: float, _pos=None) -> str:
    return f"R$ {valor_mil / 1000:,.0f} mi".replace(",", ".")


def grafico_ranking(ano: int, destino: Path) -> None:
    df = consultar("SELECT produto, valor_mil_reais FROM vw_ranking_lavouras WHERE ano = ? ORDER BY valor_mil_reais", params=(ano,))
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    barras = ax.barh(df["produto"], df["valor_mil_reais"], color=AZUL)
    ax.bar_label(barras, labels=[_milhoes(v) for v in df["valor_mil_reais"]], padding=4, fontsize=9, color="#374151")
    ax.xaxis.set_major_formatter(FuncFormatter(_milhoes))
    _estilo(ax, f"Valor da produção por lavoura — Paraíba, {ano}", "Fonte: IBGE, Produção Agrícola Municipal (tabela 5457)")
    ax.set_xlim(0, df["valor_mil_reais"].max() * 1.18)
    fig.tight_layout()
    fig.savefig(destino, facecolor="white")
    plt.close(fig)


def grafico_evolucao(destino: Path, top: int = 4) -> None:
    ultimo = consultar("SELECT MAX(ano) AS ano FROM fato_lavoura_uf")["ano"].iloc[0]
    principais = consultar(
        "SELECT produto FROM vw_ranking_lavouras WHERE ano = ? ORDER BY posicao LIMIT ?", params=(int(ultimo), top)
    )["produto"].tolist()
    df = consultar("SELECT ano, produto, valor_mil_reais FROM vw_evolucao_valor")
    cores = [AZUL, VERDE, "#D97706", "#7C3AED"]
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    for cor, produto in zip(cores, principais):
        serie = df[df["produto"] == produto]
        ax.plot(serie["ano"], serie["valor_mil_reais"], marker="o", linewidth=2.2, color=cor, label=produto)
    ax.yaxis.set_major_formatter(FuncFormatter(_milhoes))
    ax.grid(axis="y", color="#E5E7EB", linewidth=0.8)
    _estilo(ax, "Evolução do valor da produção — 4 principais lavouras", "Paraíba, valores nominais. Fonte: IBGE/PAM")
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(destino, facecolor="white")
    plt.close(fig)


def grafico_municipios(ano: int, destino: Path, top: int = 10) -> None:
    df = consultar(
        "SELECT municipio, valor_mil_reais FROM vw_top_municipios WHERE ano = ? AND posicao <= ? ORDER BY valor_mil_reais",
        params=(ano, top),
    )
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    barras = ax.barh(df["municipio"], df["valor_mil_reais"], color=VERDE)
    ax.bar_label(barras, labels=[_milhoes(v) for v in df["valor_mil_reais"]], padding=4, fontsize=9, color="#374151")
    ax.xaxis.set_major_formatter(FuncFormatter(_milhoes))
    _estilo(ax, f"Top {top} municípios em valor das lavouras — {ano}", "Soma de todas as lavouras. Fonte: IBGE/PAM")
    ax.set_xlim(0, df["valor_mil_reais"].max() * 1.18)
    fig.tight_layout()
    fig.savefig(destino, facecolor="white")
    plt.close(fig)


def gerar_relatorio(destino: Path = config.IMG_DIR) -> Path:
    destino.mkdir(parents=True, exist_ok=True)
    ano = int(consultar("SELECT MAX(ano) AS ano FROM fato_lavoura_uf")["ano"].iloc[0])
    ano_mun = int(consultar("SELECT MAX(ano) AS ano FROM fato_municipio")["ano"].iloc[0])
    grafico_ranking(ano, destino / "ranking_lavouras.png")
    grafico_evolucao(destino / "evolucao_valor.png")
    grafico_municipios(ano_mun, destino / "top_municipios.png")

    ranking = consultar("SELECT * FROM vw_ranking_lavouras WHERE ano = ? ORDER BY posicao", params=(ano,))
    municipios = consultar("SELECT * FROM vw_top_municipios WHERE ano = ? AND posicao <= 5 ORDER BY posicao", params=(ano_mun,))
    linhas = [
        f"# Resumo — Lavouras da Paraíba ({ano})",
        "",
        "| # | Lavoura | Valor (R$ mil) | Participação entre as 10 |",
        "|---|---|---:|---:|",
    ]
    for r in ranking.itertuples():
        valor = f"{r.valor_mil_reais:,.0f}".replace(",", ".")
        pct = f"{r.participacao_pct:.1f}".replace(".", ",")
        linhas.append(f"| {r.posicao} | {r.produto} | {valor} | {pct}% |")
    linhas += ["", f"## Top 5 municípios ({ano_mun})", "", "| # | Município | Valor (R$ mil) |", "|---|---|---:|"]
    for r in municipios.itertuples():
        linhas.append(f"| {r.posicao} | {r.municipio} | {r.valor_mil_reais:,.0f} |".replace(",", "."))
    resumo = config.ROOT / "docs" / "resumo.md"
    resumo.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return resumo
