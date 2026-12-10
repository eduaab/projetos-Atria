# Entregável 10 · Documentação final da solução analítica e visual

Documento de fechamento da trilha de Análise e Visualização de Dados da Atria: o processo completo, as decisões tomadas e por quê, onde ver cada visualização e o que os dados mostram.

## 1. Resumo

A Atria reúne as pendências de todas as plataformas de uma loja de moda numa tela só. A trilha de dados respondeu a uma pergunta: **o que o lojista deveria ver primeiro, e o que os dados dizem sobre onde ele ganha e onde perde?**

Construímos o processo inteiro, de ponta a ponta:

```text
simulação com efeitos plantados ─► exportações “sujas” por plataforma ─► limpeza com log e checagens
        ─► modelo estrela ─► EDA ─► regressão ─► classificadores ─► JSON agregados
        ─► API do Painel (Java) ─► tela Painel (SVG) ─► publicação em contêiner (Render)
        └─► app Streamlit (camada analítica) ─► Streamlit Community Cloud
```

| Peça | Onde |
|---|---|
| Plano de análise | [01-plano-de-analise.md](01-plano-de-analise.md) |
| Plano de preparação | [02-plano-de-preparacao.md](02-plano-de-preparacao.md) |
| Scripts (simulação, limpeza, exportação) | `analise/gen/` |
| Log de limpeza e checagens | `analise/docs/log_preparacao.csv`, `analise/docs/checagens_qualidade.json` |
| Esquema do modelo estrela | `analise/docs/schema_postgres.sql` |
| Notebooks com saídas | `analise/notebooks/01_eda.ipynb`, `02_regressao.ipynb`, `03_classificadores.ipynb` |
| Proposta de integração e publicação | [07-proposta-de-integracao.md](07-proposta-de-integracao.md), [`docs/hospedagem.md`](../hospedagem.md) |
| App analítico em Streamlit | `analise/streamlit/` ([README](../../analise/streamlit/README.md)) |
| Dashboard e decisões visuais | [08-documentacao-do-dashboard.md](08-documentacao-do-dashboard.md); código em `PainelService.java`, `painel.js`, `graficos.js` |

## 2. Histórico das decisões

| Etapa | Decisão | Por quê | Alternativa descartada |
|---|---|---|---|
| Dados | **Simular** 4 lojas, 7 plataformas, 24 meses, com semente fixa | Não há lojistas reais conectados, e um produto de governança de dados não pode começar usando dados pessoais sem consentimento | Base pública de e-commerce: não tem conversas nem posts da mesma loja |
| Dados | Plantar efeitos **com ruído** e uma **loja de controle** | Dá para conferir se os métodos recuperam o que foi plantado, e o controle permite separar efeito da Atria de sazonalidade | Dados aleatórios: a análise não acharia nada |
| Preparação | “Sujar” as exportações como as plataformas reais fazem | Torna a limpeza um exercício real (moeda em texto, fusos, status, identidade duplicada) | Começar dos dados limpos |
| Preparação | Registrar cada passo num log com linhas antes/depois e decisão | Rastreabilidade: qualquer número pode ser auditado | Limpeza sem registro |
| Preparação | Unificar o cliente cadastrado em dois canais | É o problema que a Atria resolve; sem isso, o cliente omnichannel some da análise | Tratar cada cadastro como um cliente |
| Modelo | Esquema estrela compatível com PostgreSQL | Separa fatos e dimensões; pronto para virar banco real | Uma planilha larga |
| EDA | **Mediana** para ticket e tempo de resposta | Distribuições com cauda longa (assimetria do ticket = 1,33) | Média |
| EDA | Diferença em diferenças para o efeito da Atria | Antes/depois simples misturaria tendência de alta e sazonalidade | Comparação antes × depois sem controle |
| EDA | k-means com **k = 4** e PCA para os segmentos | A silhueta é estável de 3 a 6 grupos; 4 é o menor número que gera perfis acionáveis | k = 2 (silhueta maior, mas só separa “volta” de “não volta”) |
| Regressão | Erros-padrão robustos (HC3) | Resíduos em leque (heterocedasticidade) | Erros-padrão comuns |
| Regressão | Usar salvamentos + compartilhamentos, e não curtidas | Curtidas perdem significância e têm VIF 16,6 (acompanham o alcance) | Curtidas como métrica de sucesso |
| Classificação | Divisão **temporal** (treino até jun/2026) e baseline | Uma divisão aleatória vazaria informação do futuro; o baseline mostra quanto o modelo acrescenta | Divisão aleatória |
| Classificação | Limiar escolhido para favorecer **recall** no modelo de conversa | Responder primeiro a uma conversa que não ia comprar custa pouco; perder uma venda custa mais | Limiar 0,5 |
| Classificação | Declarar o modelo de reclamação como **fraco** e não automatizar | AP 0,08 contra 0,056 do acaso | Esconder o resultado ou forçar uso |
| Classificação | Descartar o modelo de “prioridade do alerta” | A prioridade já é uma regra sobre as mesmas variáveis: o modelo só reaprenderia a regra | Treinar mesmo assim |
| Publicação | Dashboard do lojista como **tela do próprio app** | O lojista age na mesma tela; dados pessoais não saem do backend; identidade visual única | BI externo (ver entregável 7) |
| Publicação | Camada analítica num **app Streamlit** separado, com os mesmos dados | Mostra o método com interação (limiar, k, filtros) reaproveitando o Python da análise; publicação grátis; dados simulados podem ser públicos | Power BI/Looker: uma terceira cópia dos números, feita à mão e sem os modelos |
| Publicação | Modelo de conversa recalculado **em Java** e conferido contra o Python por teste | O Painel não depende de Python em produção | Servir o modelo por um serviço Python à parte |
| Visual | Uma pergunta por seção, caixa de leitura em cada uma, seções da urgência para o contexto | Público não analista e com pouco tempo | Painel de BI tradicional com muitos gráficos soltos |
| Visual | Período filtrável só em “Como foi ontem e o período” | Evita que um filtro mude a tela toda sem o lojista perceber | Filtro global de período |

### Linha do tempo (git)

| Data | Marco |
|---|---|
| 20/10/2026 | Modelo de domínio e seed da loja fictícia |
| 21/11/2026 | Dados analíticos simulados, API do Painel, gráficos em SVG, Painel no menu, chance de venda em Java |
| 03–04/12/2026 | Ajustes da equipe de Design no visual (tokens, chips do Painel, tipografia), modo claro, modo roteiro e hospedagem |
| 10/12/2026 | Segmentação de clientes (k-means + PCA) na EDA, documentação dos entregáveis de CC e app Streamlit da camada analítica |

## 3. Visualizações implementadas

### App Streamlit

Sete páginas (Início, Preparação dos dados, Análise exploratória, Segmentos de clientes, Regressão, Classificadores, Efeito Atria), descritas no entregável 7. Para ver: `streamlit run analise/streamlit/app.py` ou o endereço publicado: **[https://projetos-atria-avd.streamlit.app/](https://projetos-atria-avd.streamlit.app/)**.

![App Streamlit: classificadores](img/streamlit/classificadores.png)

### Painel (app)

Capturas da versão atual em `docs/cc/img/painel/`, comentadas no [entregável 8](08-documentacao-do-dashboard.md). Para ver ao vivo: `mvn spring-boot:run` → `http://localhost:8080/#/painel`, ou o endereço do Render (ver `docs/hospedagem.md`).

![Painel](img/painel/painel_topo.png)

### Notebooks

Figuras geradas pelos notebooks (`analise/out/fig`, cópia em `docs/cc/img/notebooks/`):

| Figura | O que mostra |
|---|---|
| ![](img/notebooks/eda_margem.png) | Margem líquida por canal |
| ![](img/notebooks/eda_mensal.png) | Receita mensal: tendência e sazonalidade |
| ![](img/notebooks/eda_corr.png) | Matriz de correlação de atendimento × conversão |
| ![](img/notebooks/eda_conv_faixa.png) | Conversão por faixa de tempo de resposta |
| ![](img/notebooks/eda_segmentos_pca.png) | Segmentos de clientes no plano do PCA e cargas das componentes |
| ![](img/notebooks/eda_did.png) | Tempo de resposta: lojas com Atria × controle |
| ![](img/notebooks/reg_dispersao.png) | Dispersão e linha de tendência: engajamento × conversas |
| ![](img/notebooks/reg_residuos.png) | Resíduos, histograma e QQ-plot |
| ![](img/notebooks/reg_logit_curva.png) | Probabilidade de conversão × tempo de resposta |
| ![](img/notebooks/clf1.png) | Modelo de conversa: matriz de confusão, ROC, precisão × recall |
| ![](img/notebooks/clf2.png) | Modelo de reclamação: matriz de confusão, ROC, precisão × recall |

## 4. Síntese dos insights

Números do histórico completo (4 lojas, dez/2024 a nov/2026), salvo indicação.

1. **Receita não é lucro.** A margem líquida é de ~33–34% nos marketplaces clássicos (Mercado Livre, Shopee, Shein), 43% no TikTok Shop e 48% na loja própria. A pergunta certa é “onde eu **fico** com mais?”, e não “onde eu vendo mais?”.
2. **O crescimento mistura tendência e calendário.** A receita mensal sobe de ~R$ 200 mil para ~R$ 320–330 mil, com picos sazonais. Qualquer “antes e depois” precisa de controle.
3. **A demora custa venda.** A conversão cai de 37% (resposta em até 15 min) para 20% (mais de 24 h). Na regressão logística, com os outros fatores fixos, dobrar o tempo de resposta multiplica as chances de venda por ~0,82. A queda é mais forte nas primeiras horas, o que sustenta a regra simples “responder em até 1 hora”.
4. **Salvar e compartilhar, não curtir.** Cada salvamento ou compartilhamento está associado a ~0,06 conversa a mais (R² = 0,94). Com curtidas e comentários no mesmo modelo, só salvamentos e compartilhamentos mantêm efeito claro. Reels e carrosséis geram muito mais conversas que fotos.
5. **Quatro tipos de cliente.** Recorrentes omnichannel (~2,6 mil, ~4,8 pedidos, gasto mediano de ~R$ 795), compra única barata (~4,2 mil, ~R$ 90), ocasionais de ticket alto (~6,8 mil, ~R$ 245) e caçadores de desconto (~3,1 mil, desconto médio de 10% e ~290 dias sem comprar). Só o primeiro grupo compra em mais de um canal: é ele que mais precisa da identidade unificada da Atria, e o último é o alvo de reativação.
6. **Dá para priorizar a fila de mensagens.** O modelo de conversa tem AUC 0,855 (contra 0,80 do baseline só com intenção e canal). No limiar escolhido: acurácia 0,76, precisão 0,55, recall 0,81, F1 0,65. Ele encontra 4 de cada 5 conversas que viram pedido, e é por isso que o Painel ordena as mensagens paradas pela chance de venda.
7. **Reclamação não se prevê bem pedido a pedido.** O modelo de reclamação fica pouco acima do acaso (AUC 0,60; AP 0,08 contra 0,056). O que o lojista controla é o prazo: a reclamação é de 8,2% com envio atrasado contra 5,3% no prazo.
8. **A Atria está associada a melhor atendimento.** Nas lojas que adotaram, a mediana do tempo de primeira resposta cai de ~230–250 min para ~105–140 min, enquanto a loja de controle fica em ~260–275 min. Na loja de demonstração, mensagens respondidas em até 1 h passaram de 16,7% para 35,4%, pedidos com atraso de 14,9% para 6,3%, e o tempo para resolver reclamação de 83 h para 44 h.

## 5. Limitações

- **Os dados são simulados.** Os métodos reencontram efeitos que nós plantamos; o trabalho demonstra o processo e a leitura, não estima o mercado real. Taxas e fretes são hipóteses.
- Regressão e correlação mostram associação. A leitura causal do efeito da Atria se apoia no desenho com loja de controle, que é uma só loja e oscila com o acaso.
- Os segmentos de clientes se sobrepõem (silhueta ~0,27): são tendências, não fronteiras.
- O resultado das sessões com usuários ainda precisa ser registrado (entregável 8, seção 4).

## 6. Próximos passos

1. Trocar a simulação por dados reais das APIs das plataformas, com o `prep.py` como porta de entrada, e repetir as análises como teste.
2. Levar os segmentos de clientes para a tela Clientes (ex.: filtro “caçadores de desconto sem compra há 6 meses”).
3. Retreinar o modelo de conversa periodicamente e monitorar a calibração.
4. Mover o modelo estrela para PostgreSQL (o esquema já está pronto).

## 7. Como reproduzir tudo

```bash
# análise (na pasta analise/)
python gen/gen_world.py && python gen/gen_tables.py && python gen/export_raw.py && python gen/prep.py
python gen/make_nbs.py
(cd notebooks && jupyter nbconvert --to notebook --execute --inplace *.ipynb)
python gen/export_painel.py ../src/main/resources/analise   # opcional: atualiza os dados do Painel

# app analítico (na raiz)
pip install -r analise/streamlit/requirements.txt
streamlit run analise/streamlit/app.py

# app (na raiz)
mvn test
mvn spring-boot:run      # http://localhost:8080/#/painel
```
