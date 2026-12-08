-- Views analíticas usadas pelo relatório e pelo dashboard.

-- Ranking das lavouras por valor da produção em cada ano, com participação no total.
CREATE VIEW vw_ranking_lavouras AS
SELECT
    f.ano,
    p.produto,
    f.valor_mil_reais,
    f.producao_t,
    f.area_colhida_ha,
    f.rendimento_kg_ha,
    RANK() OVER (PARTITION BY f.ano ORDER BY f.valor_mil_reais DESC) AS posicao,
    ROUND(100.0 * f.valor_mil_reais / SUM(f.valor_mil_reais) OVER (PARTITION BY f.ano), 2) AS participacao_pct
FROM fato_lavoura_uf f
JOIN dim_produto p USING (cod_produto);

-- Evolução anual do valor de cada lavoura, com variação em relação ao ano anterior.
CREATE VIEW vw_evolucao_valor AS
SELECT
    f.ano,
    p.produto,
    f.valor_mil_reais,
    LAG(f.valor_mil_reais) OVER (PARTITION BY f.cod_produto ORDER BY f.ano) AS valor_ano_anterior,
    ROUND(
        100.0 * (f.valor_mil_reais - LAG(f.valor_mil_reais) OVER (PARTITION BY f.cod_produto ORDER BY f.ano))
        / LAG(f.valor_mil_reais) OVER (PARTITION BY f.cod_produto ORDER BY f.ano),
        2
    ) AS variacao_pct
FROM fato_lavoura_uf f
JOIN dim_produto p USING (cod_produto);

-- Municípios ordenados pelo valor total das lavouras em cada ano.
CREATE VIEW vw_top_municipios AS
SELECT
    f.ano,
    m.municipio,
    f.valor_mil_reais,
    f.area_colhida_ha,
    RANK() OVER (PARTITION BY f.ano ORDER BY f.valor_mil_reais DESC) AS posicao
FROM fato_municipio f
JOIN dim_municipio m USING (cod_ibge)
WHERE f.valor_mil_reais IS NOT NULL;
