<div align="center">

# 🌱 Agro PB em Dados

**Pipeline ETL que transforma os dados públicos do IBGE sobre a agricultura da Paraíba em um banco analítico, relatórios e um dashboard interativo.**

![Python](https://img.shields.io/badge/Python-3.12-1E4D7B?style=flat-square&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-ETL-1E4D7B?style=flat-square&logo=pandas&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-modelo%20dimensional-1E4D7B?style=flat-square&logo=sqlite&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-1E4D7B?style=flat-square&logo=streamlit&logoColor=white)
![CI](https://github.com/genuinovictor/agro-pb-pipeline/actions/workflows/ci.yml/badge.svg)

</div>

---

## Por que este projeto existe

A agricultura familiar e a cana-de-açúcar movimentam a economia de boa parte dos 223 municípios da Paraíba, mas os dados oficiais ficam espalhados em tabelas difíceis de consultar. Este projeto automatiza o caminho completo: **coleta na API do IBGE → limpeza e validação → modelo dimensional em SQL → gráficos e dashboard**.

A ideia nasceu do meu trabalho com sistemas de atendimento a agricultores na EMPAER-PB, onde dados confiáveis sobre a produção local fazem diferença no planejamento.

## O que os dados mostram

<img src="docs/img/ranking_lavouras.png" width="100%">

- **O valor das 10 principais lavouras mais que dobrou:** de R$ 1,05 bilhão em 2014 para R$ 2,41 bilhões em 2023 (valores nominais).
- **A cana-de-açúcar cresceu em valor, não em volume:** a produção em toneladas subiu cerca de 5% entre 2014 e 2023, enquanto o valor da produção foi multiplicado por 2,6.
- **A produção é concentrada:** os 10 maiores municípios somam 52% do valor das lavouras do estado em 2023, liderados por Pedras de Fogo, Santa Rita e Mamanguape.

<img src="docs/img/evolucao_valor.png" width="49%"> <img src="docs/img/top_municipios.png" width="49%">

O resumo completo em tabela está em [`docs/resumo.md`](docs/resumo.md).

## Arquitetura

```mermaid
flowchart LR
    A[API SIDRA / IBGE<br>tabela 5457] -->|extract.py<br>retentativas + snapshot| B[(data/raw<br>JSON bruto)]
    B -->|transform.py<br>pandas + regras de qualidade| C[Tabelas tipadas]
    C -->|load.py| D[(SQLite<br>dimensões + fatos)]
    D -->|views.sql| E[Views analíticas]
    E --> F[report.py<br>gráficos + resumo]
    E --> G[Streamlit<br>dashboard]
```

| Etapa | O que faz |
|---|---|
| **Extração** | Consulta a API SIDRA com retentativas e backoff exponencial. Se a API cair, usa o último snapshot salvo em `data/raw`, então o pipeline nunca quebra por instabilidade externa. |
| **Transformação** | Converte o formato da SIDRA para tabelas limpas, trata os símbolos de valor ausente do IBGE (`-`, `...`, `X`) e aplica regras de qualidade: sem duplicidade, sem valores negativos e apenas municípios da Paraíba. |
| **Carga** | Modelo dimensional com `dim_produto`, `dim_municipio`, `fato_lavoura_uf` e `fato_municipio`, com chaves primárias e estrangeiras. |
| **Análise** | Views SQL com funções de janela (`RANK`, `LAG`, `SUM OVER`) para ranking, participação e variação ano a ano. |
| **Entrega** | Gráficos em PNG, resumo em Markdown e dashboard interativo com filtros por ano, lavoura e município. |

## Como rodar

```bash
git clone https://github.com/genuinovictor/agro-pb-pipeline.git
cd agro-pb-pipeline
python -m venv .venv && source .venv/bin/activate   # no Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m pipeline              # baixa os dados atualizados do IBGE
python -m pipeline --offline    # ou usa o snapshot incluído no repositório

streamlit run dashboard/app.py  # abre o dashboard em http://localhost:8501
pytest -q                       # roda os testes
```

## Exemplo de consulta

```sql
-- Lavouras que mais cresceram em valor de 2022 para 2023
SELECT produto, valor_ano_anterior, valor_mil_reais, variacao_pct
FROM vw_evolucao_valor
WHERE ano = 2023
ORDER BY variacao_pct DESC;
```

## Estrutura

```
agro-pb-pipeline/
├── pipeline/          # extract, transform, load, report e CLI
├── sql/views.sql      # views analíticas
├── dashboard/app.py   # dashboard Streamlit
├── data/raw/          # snapshot dos dados brutos do IBGE
├── docs/              # gráficos e resumo gerados
├── tests/             # testes de transformação, qualidade e carga
└── .github/workflows/ # CI: testes + pipeline completo a cada push
```

## Próximos passos

- [ ] Cruzar com dados de chuva do INMET para analisar o impacto da seca nas safras
- [ ] Orquestrar a execução anual com Airflow ou GitHub Actions agendado
- [ ] Publicar o dashboard no Streamlit Community Cloud

## Fonte dos dados

IBGE, Produção Agrícola Municipal, [tabela 5457](https://sidra.ibge.gov.br/tabela/5457): área colhida, quantidade produzida, rendimento médio e valor da produção das lavouras temporárias e permanentes. Valores monetários em mil reais correntes de cada ano.

---

<div align="center">
Feito por <a href="https://www.linkedin.com/in/joaovictorgenuino/">João Victor Genuino</a> · Licença MIT
</div>
