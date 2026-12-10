# Entregável 8 · Dashboard consolidado: decisões visuais, insights e melhorias

Documentação breve da versão consolidada do Painel da Atria. Ferramenta, estrutura e publicação estão no [entregável 7](07-proposta-de-integracao.md).

**Situação:** os dados estão carregados (JSON de `src/main/resources/analise`), todas as seções têm gráficos interativos (filtros e dicas ao passar o mouse) e cada seção tem um texto de interpretação gerado a partir dos dados. Para conferir: `mvn spring-boot:run` e abrir `http://localhost:8080/#/painel`.

A camada analítica, para quem avalia o método, está no app Streamlit (`analise/streamlit`, ver entregável 7); ele usa os mesmos dados e a mesma lógica de caixa de leitura em cada página.

As capturas abaixo são da loja de demonstração (Flor de Lis Moda), com dados até 20/11/2026, tema escuro.

![Topo do Painel](img/painel/painel_topo.png)

## 1. Decisões visuais por seção

### O que precisa de mim agora

![O que precisa de mim agora](img/painel/p-pendencias.png)

- **Três colunas** (mensagens, pedidos, reclamações): a proximidade agrupa o que é do mesmo tipo (Gestalt) e o lojista vê o volume de cada fila no título (“Mensagens paradas (9)”).
- Cada mensagem tem uma **barra de chance de venda** calculada pelo modelo de conversa (entregável 5) e a lista vem **ordenada por essa chance**. O modelo aparece como ordem e uma barra, sem AUC nem jargão.
- Tempo parado e prazo em **etiquetas coloridas** (amarelo, vermelho) com o número escrito: a cor chama a atenção, o texto dá a informação.

### Como foi ontem e o período

![Como foi ontem e o período](img/painel/p-ontem.png)

- **Cartões de KPI** para leitura em segundos. Toda variação tem uma referência explícita: ontem contra a **média dos últimos 4 dias iguais da semana** (sexta contra sexta, para não confundir o padrão semanal com desempenho) e o período contra o período anterior.
- A variação usa **seta + sinal + cor**, e a cor segue o sentido de “bom” de cada métrica: cancelamento que cai aparece em verde.
- **Linha** de receita e lucro com duas cores de série e legenda acima do gráfico. A granularidade muda sozinha com o período (dia, semana, mês) para não amontoar pontos.
- Os **chips de período** ficam só nesta seção, de propósito: as outras seções usam sempre 30 dias, para que um filtro não mude a tela inteira sem o lojista perceber.

### Onde estou ganhando e onde estou perdendo

![Onde estou ganhando e onde estou perdendo](img/painel/p-canais.png)

- **Dois gráficos de barras horizontais**, receita e margem, lado a lado e cada um ordenado pelo próprio valor. Separar evita um gráfico com dois eixos, que confunde.
- A **tabela** traz os números exatos (cancelados, atrasados, reclamações) para quem quer conferir, com a variação da margem em pontos percentuais (pp).

### Canais de relacionamento

![Canais de relacionamento](img/painel/p-atendimento.png)

- “A demora custa venda”: **barras por faixa de tempo de resposta**, com o número de conversas de cada faixa embaixo. Mostrar o tamanho da amostra evita que uma faixa com 19 conversas pese tanto quanto uma com 153.
- **Linha semanal** do percentual respondido em até 1 hora, para mostrar tendência.
- Posts: **barras** por formato e por faixa de salvamentos + compartilhamentos, e a **tabela dos melhores posts**.

### Reputação nos marketplaces

![Reputação nos marketplaces](img/painel/p-reputacao.png)

- **Um cartão por marketplace** com o nível em etiqueta colorida (verde, amarelo, laranja, vermelho, como os próprios marketplaces) e uma **sparkline** de 26 semanas: a forma da tendência importa mais que o valor exato, então não há eixo.
- Frase de comparação com 4 semanas atrás (“Há 4 semanas estava em verde”).

### Quem são meus clientes

![Quem são meus clientes](img/painel/p-clientes.png)

- KPIs de novos e recorrentes; **tabela** omnichannel × canal único; **barras** das principais cidades.
- O texto de leitura avisa que a diferença de gasto é associação, não causa (“não que incentivar um segundo canal cause mais compras”).

### Efeito Atria

![Efeito Atria](img/painel/p-efeito.png)

- **Linha semanal** com **marcador vertical** na data de adoção e **faixa sombreada** nas 8 semanas de adaptação: o leitor compara o antes e o depois sem precisar ler datas.
- **Barras pareadas** antes (cinza, referência) × depois (cor) na mesma escala, com selo “melhorou/piorou”. O selo respeita o sentido da métrica: menos mensagens sem resposta é melhora.
- O texto avisa a limitação: é a loja comparada com ela mesma, e a época do ano também pesa. A comparação com loja de controle fica no notebook de EDA.

### Bastidores e Conformidade

![Bastidores](img/painel/p-modelos.png)

![Conformidade e LGPD](img/painel/p-lgpd.png)

- “Bastidores” traduz os classificadores em **duas comparações de barras**: conversão média × conversas indicadas pelo modelo, e reclamação com envio no prazo × com atraso.
- “Conformidade e LGPD” liga o Painel ao resto do produto com botões para Riscos e Relatórios.

## 2. Princípios aplicados em toda a tela

| Princípio | Como aparece |
|---|---|
| Clareza | Títulos que são perguntas do lojista; rótulo de valor na ponta de cada barra; formatos brasileiros (R$ 31.933; 47,9%). |
| Contraste | Fundo escuro com cartões em camadas (fundo da página, seção, cartão); só duas cores de série; cinza para a referência. |
| Hierarquia visual | Título da página (24 px) > título da seção (20) > subtítulo do gráfico (18) > texto (14); a seção mais urgente fica no topo. |
| Usabilidade | Atalhos para cada seção; filtros com estado visível (`aria-pressed`); dicas ao passar o mouse nos pontos; estado vazio com mensagem; tema claro opcional. |
| Honestidade | Mediana onde há cauda longa; tamanho da amostra visível; avisos de associação × causa; modelo fraco apresentado como fraco. |

## 3. Principais insights que o Painel comunica

Números da loja de demonstração nos 30 dias até 20/11/2026 (os do histórico completo estão na [documentação final](10-documentacao-final.md)):

1. **Receita não é lucro.** A Nuvemshop traz a maior receita (R$ 31.933) e a melhor margem (47,9%); a pior margem é a do Mercado Livre (36,3%), que também tem o maior índice de atraso (10,3%).
2. **A demora custa venda.** Quem recebe resposta em até 15 minutos fecha pedido em 32,4% dos casos; quem espera de 4 a 24 horas, em 20,3%.
3. **Reels puxam conversa.** Reels geram em média 8,4 conversas por post; os posts mais salvos e compartilhados abrem 9 conversas cada, contra 0,3 dos menos salvos.
4. **Cliente omnichannel vale mais:** R$ 1.041 de gasto médio no histórico (5,6 pedidos) contra R$ 257 (1,4 pedido) de quem compra em um canal só.
5. **Reputação em risco:** os 4 marketplaces estão fora da faixa verde; o mais frágil é a Shein (laranja, 10% de atraso).
6. **Efeito Atria:** mensagens respondidas em até 1 hora passaram de 16,7% para 35,4%; pedidos enviados com atraso, de 14,9% para 6,3%; tempo para resolver reclamação, de 83 h para 44 h.

## 4. Melhorias a partir de feedback

### Já feitas

| Origem | O que mudou | Commit |
|---|---|---|
| Revisão da equipe de Design (Figma) | Chips de filtro do Painel com contorno `border-strong` e estado ativo `brand-subtle` | `110edfc` |
| Revisão da equipe de Design | Tipografia na escala do Figma (texto base 14, títulos 24/20/18) e fonte Inter | `161bc49`, `21bf159` |
| Revisão da equipe de Design | Caixas de sucesso e aviso, badges de prazo e prioridade em pares container/on-container | `21a53b4`, `ff6fb91` |
| Ajuste da equipe | Botão para alternar modo escuro e modo claro | `a67cf61` |
| Revisão da documentação de CC | Cabeçalhos da tabela de clientes cortados: viraram “Pedidos” e “Gasto médio”, com o subtítulo “Médias por cliente, em todo o histórico.” | — |
| Ajuste da equipe | Textos de quantidade sem “(s)” e frase da Home mais clara | `6c1dda3` |
| Preparação do teste com usuários | Modo roteiro com data simulada, dados fixos e página do moderador | `8416515`, `fa703f9` |

### Encontradas nesta revisão (pendentes)

| Problema | Onde | Sugestão |
|---|---|---|
| Em 30 dias, algumas faixas têm poucas conversas (19 em “mais de 24 h”) e a queda da conversão não aparece tão limpa quanto no histórico | “A demora custa venda” | Mostrar a faixa com menos de 30 conversas em tom mais claro, ou usar 90 dias nesse gráfico |
| Barras de formato de post com poucos posts no mês (4 carrosséis) | “Instagram: o que gera conversa” | Mesma regra de amostra mínima |

### Do teste com usuários

> **Para preencher depois das sessões.** As sessões com usuários conduzidas pela equipe de Design (modo roteiro, ver `docs/modo-roteiro.md`) ainda não têm resultado registrado neste repositório. Ao terminar, registrar aqui o que os participantes disseram sobre o Painel e o que mudou por causa disso.

| Participante / sessão | O que aconteceu | Mudança feita |
|---|---|---|
| | | |
