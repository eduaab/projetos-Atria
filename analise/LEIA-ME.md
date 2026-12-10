# Trilha de Análise e Visualização de Dados — Atria

Dados 100% simulados (4 lojas de moda, 7 plataformas, 01/12/2024 a 20/11/2026), reprodutíveis: mesma semente, mesmos dados.
Requisitos: Python 3.10+ com pandas, numpy, scikit-learn, statsmodels, matplotlib, nbformat, nbconvert, ipykernel.

Os documentos dos entregáveis (planos, decisões e documentação final) estão em [`../docs/cc`](../docs/cc/README.md).

## O que está no repositório

- `gen/`: geração dos dados simulados, limpeza e exportação para o Painel.
- `docs/`: esquema PostgreSQL do modelo, log de limpeza e checagens de qualidade.
- `notebooks/`: EDA (com segmentação de clientes por k-means e PCA), regressão e classificadores, com saídas.
- `streamlit/`: app interativo da parte de AVD, com os mesmos dados (ver [`streamlit/README.md`](streamlit/README.md)).

As pastas `data/` (staging bruto, dados limpos e modelo core, em CSV) e `out/` (figuras) não são versionadas: os scripts as recriam iguais.

## Como refazer tudo do zero (a partir desta pasta)

    python gen/gen_world.py        # simula o mundo (efeitos plantados com ruído) -> data/_estado.pkl
    python gen/gen_tables.py       # tabelas do modelo -> data/core/*.csv
    python gen/export_raw.py       # suja os dados de propósito -> data/raw/*.csv (staging)
    python gen/prep.py             # limpa o staging -> data/clean/*.csv, docs/log_preparacao.csv, docs/checagens_qualidade.json
    python gen/make_nbs.py         # recria os notebooks
    cd notebooks && jupyter nbconvert --to notebook --execute --inplace *.ipynb   # executa e salva figuras em out/fig
    python gen/export_painel.py <pasta>   # JSON do painel (use ../src/main/resources/analise)
    python gen/export_streamlit.py        # dados compactos do app Streamlit -> streamlit/dados

O modelo de conversa exportado por `gen/export_painel.py` (`modelo_conversa.json`) é calculado dentro da Atria, em Java, e o teste `ModeloConversaTest` o confere contra o Python.
