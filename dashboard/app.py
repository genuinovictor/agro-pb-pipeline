"""Dashboard interativo: ``streamlit run dashboard/app.py`` (rode o pipeline antes)."""

import sqlite3
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))
from pipeline import config  # noqa: E402

st.set_page_config(page_title="Agro PB em dados", page_icon="🌱", layout="wide")


@st.cache_data
def ler(sql: str, params: tuple = ()) -> pd.DataFrame:
    with sqlite3.connect(config.DB_PATH) as con:
        return pd.read_sql_query(sql, con, params=params)


if not config.DB_PATH.exists():
    st.error("Banco não encontrado. Rode `python -m pipeline --offline` primeiro.")
    st.stop()

st.title("🌱 Agro PB em dados")
st.caption("Produção agrícola da Paraíba a partir da Produção Agrícola Municipal (IBGE, tabela 5457).")

anos = ler("SELECT DISTINCT ano FROM fato_lavoura_uf ORDER BY ano DESC")["ano"].tolist()
ano = st.sidebar.selectbox("Ano", anos)
ranking = ler("SELECT * FROM vw_ranking_lavouras WHERE ano = ? ORDER BY posicao", (ano,))
anterior = ler("SELECT SUM(valor_mil_reais) AS v FROM fato_lavoura_uf WHERE ano = ?", (ano - 1,))["v"].iloc[0]

total = ranking["valor_mil_reais"].sum()
c1, c2, c3 = st.columns(3)
c1.metric("Valor das 10 lavouras", f"R$ {total / 1000:,.0f} mi".replace(",", "."),
          f"{(total / anterior - 1) * 100:.1f}% vs {ano - 1}" if anterior else None)
c2.metric("Lavoura líder", ranking.iloc[0]["produto"], f"{ranking.iloc[0]['participacao_pct']:.0f}% do valor")
c3.metric("Área colhida", f"{ranking['area_colhida_ha'].sum():,.0f} ha".replace(",", "."))

col_a, col_b = st.columns(2)
with col_a:
    st.subheader("Valor por lavoura (R$ mil)")
    st.bar_chart(ranking.set_index("produto")["valor_mil_reais"], horizontal=True)
with col_b:
    st.subheader("Evolução do valor (R$ mil)")
    produtos = st.multiselect("Lavouras", ranking["produto"].tolist(), default=ranking["produto"].head(4).tolist())
    evolucao = ler("SELECT ano, produto, valor_mil_reais FROM vw_evolucao_valor")
    evolucao = evolucao[evolucao["produto"].isin(produtos)].pivot(index="ano", columns="produto", values="valor_mil_reais")
    st.line_chart(evolucao)

st.subheader("Municípios")
anos_mun = ler("SELECT DISTINCT ano FROM fato_municipio ORDER BY ano DESC")["ano"].tolist()
ano_mun = ano if ano in anos_mun else anos_mun[0]
municipios = ler("SELECT posicao, municipio, valor_mil_reais, area_colhida_ha FROM vw_top_municipios WHERE ano = ? ORDER BY posicao", (ano_mun,))
busca = st.text_input("Buscar município")
if busca:
    municipios = municipios[municipios["municipio"].str.contains(busca, case=False)]
st.dataframe(municipios, hide_index=True, width="stretch")
st.caption(f"Dados municipais de {ano_mun}.")
