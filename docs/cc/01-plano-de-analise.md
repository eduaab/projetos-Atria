# Entregável 1 · Plano de análise

Trilha de Análise e Visualização de Dados da Atria. Este plano define o que queremos responder, com quais dados, por meio de quais métricas e com quais gráficos, e por que cada gráfico é o tipo certo para a pergunta.

## 1. Contexto e público

A Atria é a primeira tela que o dono de uma loja de moda pequena ou média abre no dia. Ele vende em várias plataformas (Mercado Livre, Shopee, Shein, Nuvemshop, TikTok Shop) e atende em WhatsApp Business e Instagram. Esse leitor tem pouco tempo, não é analista e decide coisas práticas: qual mensagem responder primeiro, qual pedido despachar, onde vale a pena vender.

Por isso a análise tem duas camadas:

| Camada | Onde fica | Leitor | Tom |
|---|---|---|---|
| Análise completa | `analise/notebooks` (EDA, regressão, classificadores) | equipe e professores | técnico, com método, limitações e testes |
| Comunicação | tela **Painel** do app | lojista | frases curtas, poucos gráficos, decisão do dia |

## 2. Perguntas de análise

| # | Pergunta | Por que importa para o lojista |
|---|---|---|
| P1 | Onde a loja ganha e onde perde dinheiro? A receita de cada canal vira lucro na mesma proporção? | Vender mais num canal de comissão alta pode render menos do que vender menos na loja própria. |
| P2 | Como as vendas se comportam no tempo? Há tendência e sazonalidade? | Sem separar calendário de gestão, qualquer “antes e depois” engana. |
| P3 | O tempo até a primeira resposta muda a chance de a conversa virar pedido? Quanto? | Define a ordem em que as mensagens paradas devem ser respondidas. |
| P4 | Que tipo de post e que sinal de engajamento geram conversas de venda? | Diz que formato publicar e que métrica acompanhar (curtida ou salvamento?). |
| P5 | Quem são os clientes? Existem grupos com comportamentos diferentes? | Separa quem precisa de identidade unificada (compra em vários canais) de quem precisa ser reativado. |
| P6 | Dá para prever, no momento da resposta, quais conversas vão virar pedido? E quais pedidos vão virar reclamação? | Transforma a lista de pendências em uma fila priorizada. |
| P7 | A loja melhorou depois de adotar a Atria, descontando sazonalidade e tendência? | É a prova de valor do produto. |

## 3. Dados utilizados

Os dados são **simulados** (ver o plano de preparação, entregável 2): 4 lojas de moda, 7 plataformas, de 01/12/2024 a 20/11/2026, gerados com semente fixa. O modelo segue um esquema estrela documentado em `analise/docs/schema_postgres.sql`.

| Tabela | Grão | Uso principal |
|---|---|---|
| `fato_pedido` (31,4 mil linhas) | um pedido | P1, P2, P5, P6 (reclamação), P7 (atraso) |
| `fato_conversa` (47,3 mil) | uma conversa de WhatsApp/Instagram | P3, P6 (conversão), P7 |
| `fato_post_instagram` (2 mil) | um post | P4, P7 (redes) |
| `fato_reclamacao`, `fato_pendencia`, `fato_reputacao_semana` | evento / semana | P6, P7, reputação no Painel |
| `dim_loja`, `dim_cliente`, `dim_plataforma`, `dim_produto`, `dim_calendario` | dimensões | segmentação, data de adoção da Atria, eventos comerciais |

## 4. Métricas previstas

| Métrica | Definição | Pergunta |
|---|---|---|
| Receita | soma de `valor_itens` dos pedidos não cancelados | P1, P2 |
| Lucro líquido | receita + frete cobrado − taxa da plataforma − frete pago − custo dos produtos − reembolsos e custos de devolução | P1 |
| Margem líquida (%) | lucro líquido ÷ receita | P1 |
| Ticket mediano | mediana do valor do pedido (a distribuição tem cauda longa, então a média distorce) | P1, P5 |
| Taxa de conversão em 7 dias | conversas que geraram pedido em até 7 dias ÷ conversas | P3, P6 |
| Tempo até a 1ª resposta | minutos entre a primeira mensagem do cliente e a primeira resposta da loja (mediana e % em até 1 h) | P3, P7 |
| Conversas por post | conversas abertas nas 48 h após o post | P4, P7 |
| Recência, frequência, gasto, ticket, desconto, nº de canais | por cliente (base do agrupamento) | P5 |
| AUC-ROC, precisão média (AP), acurácia, precisão, recall, F1 | métricas dos classificadores, no conjunto de teste | P6 |
| Diferença em diferenças | (depois − antes nas lojas com Atria) − (depois − antes na loja de controle) | P7 |

## 5. Técnicas

- **Descritiva:** distribuições, séries mensais, agregações por canal e por faixa.
- **Multivariada:** matriz de correlação, k-means com PCA para os segmentos de clientes.
- **Regressão:** linear (engajamento → conversas, com resíduos e erros robustos) e logística (tempo de resposta → conversão, com controles).
- **Classificação:** regressão logística e gradient boosting, com divisão temporal (treino até jun/2026, teste depois) e comparação com um baseline.
- **Inferência causal simples:** loja de controle que nunca adota a Atria e adoção escalonada nas outras três.

## 6. Objetivos da comunicação visual

1. **Uma decisão por bloco.** Cada seção do Painel responde a uma pergunta do lojista, no título (“O que precisa de mim agora”, “Onde estou ganhando e onde estou perdendo”).
2. **Mostrar o número e dizer o que ele significa.** Todo gráfico vem com uma caixa de leitura em português simples, gerada a partir dos dados.
3. **Comparar sempre com uma referência.** Nenhum número aparece sozinho: ontem contra a média do mesmo dia da semana, período contra o período anterior, antes contra depois.
4. **Ser honesto.** Mediana em vez de média quando há cauda longa; aviso quando a comparação antes/depois não tem controle; modelo fraco declarado como fraco.
5. **Pouco esforço de leitura.** Rótulos diretos nas barras, sem legenda para decifrar quando houver uma série só, poucas cores.

## 7. Visualizações planejadas e justificativa

A escolha segue a hierarquia de precisão perceptiva de Cleveland e McGill: julgamos **posição numa escala comum** com mais precisão do que comprimento, e comprimento com mais precisão do que ângulo, área ou cor. Também seguimos os princípios de Gestalt (proximidade e semelhança para agrupar) e a regra de Tufte de reduzir tinta que não carrega dado.

| Pergunta | Visualização | Por que esse tipo | Alternativa descartada |
|---|---|---|---|
| P1 receita e margem por canal | **Barras horizontais ordenadas**, uma para receita e outra para margem, lado a lado, com tabela de apoio | Comprimento sobre base comum é a comparação mais precisa entre categorias; horizontal deixa o nome do canal legível; ordenar pelo valor elimina a busca visual. Separar receita e margem evita dois eixos no mesmo gráfico. | Pizza (ângulo é lido com pouca precisão, e margem não é parte de um todo) |
| P2 série no tempo | **Linha** com pontos (receita e lucro) | Posição numa escala comum ligada por linha mostra tendência e picos; o eixo X contínuo respeita a ordem temporal. | Barras por mês (fragmentam a leitura da tendência) |
| Distribuição do ticket | **Histograma** com a mediana marcada, e o mesmo em log | Mostra a forma (cauda longa) que justifica usar mediana. | Boxplot (esconde a forma para leigos) |
| Relações entre variáveis | **Mapa de calor da matriz de correlação**, escala divergente azul–vermelho centrada em zero, com o valor escrito em cada célula | Cor divergente separa sinal positivo e negativo de imediato; o número escrito resolve a baixa precisão da cor. | Matriz de dispersões (muitos painéis para o leitor) |
| P3 tempo de resposta × conversão | **Barras por faixa de tempo** (painel) e **curva de probabilidade** (notebook) | As faixas transformam uma relação contínua em regra prática (“responda em até 1 h”). A curva mostra que a queda é maior nas primeiras horas. | Dispersão de 47 mil pontos binários (ilegível) |
| P4 engajamento × conversas | **Dispersão com linha de tendência** e **gráficos de resíduos** | É a forma canônica de mostrar relação entre duas variáveis contínuas e checar o ajuste. | — |
| P5 segmentos | **Dispersão nas 2 componentes do PCA**, colorida por segmento, e mapa de calor das cargas | Reduz 6 variáveis a 2 eixos legíveis; a cor (matiz) é boa para categoria nominal com até ~5 grupos. | Gráfico radar (ângulo e área, leitura ruim) |
| P6 classificadores | **Matriz de confusão**, **curva ROC** e **curva precisão-recall** | São as visualizações-padrão de avaliação. A curva PR é a certa para a classe rara (reclamação), onde a ROC fica otimista. | Só acurácia (engana com classes desbalanceadas) |
| P6 no Painel | **Barra de chance** em cada mensagem parada e barras “média geral × indicadas pelo modelo” | O lojista não precisa ver AUC; precisa ver que a fila está ordenada pela chance de venda. | — |
| P7 efeito da Atria | **Linha semanal com marcador da data de adoção e faixa sombreada de adaptação**, e **barras pareadas antes/depois** com selo “melhorou/piorou” | O marcador vertical ancora a leitura no evento; barras pareadas sobre a mesma escala tornam a diferença direta. | Dois números soltos (sem noção de variação) |
| Indicadores do dia | **Cartões de KPI** com variação colorida e seta | Leitura em segundos; seta e cor redundantes (não dependem só da cor, para daltônicos). | — |

### Cores

- **Duas cores de série**, tiradas dos tokens da identidade visual (`--cor-grafico-1` e `--cor-grafico-2`: verde-limão e lilás no tema escuro, laranja e azul no tema claro), e uma cor neutra (cinza) para a referência “antes”. Poucas cores evitam que o leitor tente decifrar uma legenda.
- Verde e vermelho só para **semântica de variação** (melhorou/piorou), sempre acompanhados de seta e texto.
- As cores vêm de variáveis CSS, então o mesmo gráfico funciona no tema escuro e no claro sem mudar o código.

## 8. Onde cada pergunta é respondida

| Pergunta | Notebook | Painel |
|---|---|---|
| P1 | `01_eda` §3 | “Onde estou ganhando e onde estou perdendo” |
| P2 | `01_eda` §2, §4 | “Como foi ontem e o período” |
| P3 | `01_eda` §5–6, `02_regressao` B | “Canais de relacionamento” e “O que precisa de mim agora” |
| P4 | `01_eda` §8, `02_regressao` A | “Canais de relacionamento” (posts) |
| P5 | `01_eda` §7 | “Quem são meus clientes” |
| P6 | `03_classificadores` | “O que precisa de mim agora” e “Bastidores” |
| P7 | `01_eda` §9 | “Efeito Atria” |
