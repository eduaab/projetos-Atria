# Atria · app de Análise e Visualização de Dados (Streamlit)

**Acesse:** [https://projetos-atria-avd.streamlit.app/](https://projetos-atria-avd.streamlit.app/)

Vitrine da parte de AVD do projeto. O **Painel** do app da Atria continua sendo a tela do lojista; este app mostra o método para quem avalia a análise: preparação dos dados, exploração, segmentos de clientes, regressão, classificadores e o efeito da Atria com loja de controle.

## Páginas

| Página | O que tem | Interação |
|---|---|---|
| Início | resumo do projeto e mapa das perguntas | — |
| Preparação dos dados | linhas em cada passo da limpeza, log completo, checagens, transformações | — |
| Análise exploratória | canais (receita × margem), tempo, distribuição do ticket, atendimento (conversão por faixa e correlações), posts | filtros de loja e período; mês/semana; escala; canal de atendimento |
| Segmentos de clientes | k-means + PCA, silhueta, perfil dos segmentos, cargas das componentes | filtros; número de grupos (k) |
| Regressão | dispersão + linha de tendência, resíduos e QQ-plot, regressão múltipla com HC3 e VIF; logística do tempo de resposta | filtros; variável explicativa; cenário da curva logística |
| Classificadores | matriz de confusão, acurácia, precisão, recall, F1, AUC, AP, curvas ROC e precisão-recall | limiar de decisão |
| Efeito Atria | série da loja × controle com data de adoção, diferença em diferenças por loja | indicador; loja |

## Rodar no computador

Da **raiz do repositório**:

```bash
pip install -r analise/streamlit/requirements.txt
streamlit run analise/streamlit/app.py
```

O tema (cores da Atria) vem de `.streamlit/config.toml`, na raiz do repositório.

## Dados

O app lê `analise/streamlit/dados/*.csv.gz`, uma versão compacta (~1,8 MB) do modelo estrela, e o log de limpeza de `analise/docs/`. Para gerar de novo, depois do pipeline de `analise/gen`:

```bash
cd analise
python gen/export_streamlit.py
```

Os números são os mesmos dos notebooks e do Painel: tudo sai da mesma simulação, com a mesma semente.

## Publicar no Streamlit Community Cloud (grátis)

1. Envie o repositório para o GitHub com a pasta `analise/streamlit` e o `.streamlit/config.toml`.
2. Entre em [share.streamlit.io](https://share.streamlit.io) com a conta do GitHub e clique em **Create app** → **Deploy a public app from GitHub**.
3. Preencha: repositório, branch (`main`) e **Main file path** `analise/streamlit/app.py`.
4. Em **Advanced settings**, escolha Python 3.11 ou mais novo. As dependências vêm do `requirements.txt` da pasta do app.
5. Escolha o endereço (por exemplo `atria-avd.streamlit.app`) e clique em **Deploy**.

O app dorme depois de alguns dias sem acesso; quem abrir o link clica em “Yes, get this app back up” e ele volta em cerca de 1 minuto. Abra o link um pouco antes da apresentação.
