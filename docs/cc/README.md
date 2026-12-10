# Entregáveis de CC · Análise e Visualização de Dados

Mapa de onde está cada entregável da trilha de CC no repositório.

**App de Análise e Visualização de Dados (Streamlit):** [https://projetos-atria-avd.streamlit.app/](https://projetos-atria-avd.streamlit.app/)

| # | Entregável | Onde está |
|---|---|---|
| 1 | Plano de análise: dados, métricas, visualizações, perguntas, objetivos da comunicação visual e justificativa dos gráficos | [01-plano-de-analise.md](01-plano-de-analise.md) |
| 2 | Plano de preparação: fontes, formatos, limpeza, normalização e transformações, com justificativa | [02-plano-de-preparacao.md](02-plano-de-preparacao.md) · `analise/gen/prep.py` · `analise/docs/log_preparacao.csv` · `analise/docs/checagens_qualidade.json` |
| 3 | Análise exploratória: padrões, distribuições, correlações e agrupamentos (descritiva e multivariada) | `analise/notebooks/01_eda.ipynb` |
| 4 | Notebook de regressão: dispersão, linha de tendência e análise de resíduos | `analise/notebooks/02_regressao.ipynb` |
| 5 | Avaliação de classificadores: matriz de confusão, acurácia, precisão, recall, F1, ROC e precisão-recall | `analise/notebooks/03_classificadores.ipynb` |
| 6 | Primeira versão do dashboard interativo | tela **Painel** do app (`#/painel`) |
| 7 | Proposta de integração visual e ferramenta de publicação | [07-proposta-de-integracao.md](07-proposta-de-integracao.md) · [`../hospedagem.md`](../hospedagem.md) · [`analise/streamlit`](../../analise/streamlit/README.md) |
| 8 | Dashboard consolidado + documentação de decisões visuais, insights e melhorias | tela **Painel** e app **Streamlit** · [08-documentacao-do-dashboard.md](08-documentacao-do-dashboard.md) |
| 9 | Versão quase final para avaliação funcional | Painel publicado no Render (`docs/hospedagem.md`) e app Streamlit no Community Cloud (`analise/streamlit/README.md`) |
| 10 | Documentação final | [10-documentacao-final.md](10-documentacao-final.md) |

As imagens usadas nos documentos ficam em `img/` (capturas do Painel e figuras dos notebooks).
