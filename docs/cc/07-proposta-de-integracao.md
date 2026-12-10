# Entregável 7 · Proposta de integração visual e publicação

Como a solução analítica chega ao usuário final na web: estrutura da aplicação, organização visual das páginas e seções, e a ferramenta escolhida para publicar os dados.

## 1. Decisão: duas camadas, duas ferramentas

A análise chega ao usuário por dois caminhos, cada um com o seu público:

| Camada | Público | Ferramenta | Onde |
|---|---|---|---|
| **Produto** | o lojista, que precisa decidir o que fazer hoje | tela **Painel** do app da Atria (Spring Boot + HTML/CSS/JS), publicada como contêiner Docker no **Render** | `#/painel` |
| **Analítica** | quem avalia a análise e quer ver o método | app **Streamlit**, publicado no **Streamlit Community Cloud** | [https://projetos-atria-avd.streamlit.app/](https://projetos-atria-avd.streamlit.app/) · código em `analise/streamlit` |

As duas camadas leem os **mesmos dados** (a mesma simulação, com a mesma semente), então os números batem entre o Painel, o Streamlit e os notebooks.

### Comparação das opções

| Critério | Power BI Web / Tableau Public / Looker Studio | **Streamlit (camada analítica)** | **Tela própria no app (camada produto)** |
|---|---|---|---|
| Fica no fluxo do lojista | Não: outro endereço e, em geral, outra conta | Não | **Sim: é a primeira tela do dia, ao lado de Alertas e Clientes** |
| Liga a análise a uma ação | Não (só leitura) | Não | **Sim: a mensagem parada abre o cliente; o alerta resolve a pendência** |
| Mostra o método (resíduos, curvas, limiar, k-means) | Limitado | **Sim, em Python, com o mesmo código dos notebooks** | Não é o objetivo |
| Interação para explorar | **Alta** | **Média: filtros, seletores e limiar** | Baixa: só os filtros previstos |
| Identidade visual | Parcial | Parcial (tema com as cores da Atria) | **Total: mesmos tokens do Figma** |
| Dados pessoais (LGPD) | Dados enviados a terceiros; Tableau Public é aberto | Só dados **simulados** | Ficam no mesmo backend, CPF mascarado |
| Custo | Licença ou conta Google/Microsoft | Grátis (Community Cloud) | Baixo: um contêiner |
| Esforço de construção | Baixo | Baixo: reaproveita a análise em Python | Alto: gráficos feitos à mão em SVG |

**Por que o Painel fica no produto:** o lojista não é um analista que explora dados; ele precisa saber o que fazer agora. Um BI externo responderia “o que aconteceu”, mas não deixaria responder a mensagem, despachar o pedido ou revogar o acesso dentro da mesma tela. E, para um produto de governança de dados, mandar dados reais de clientes para uma ferramenta pública seria contraditório.

**Por que o Streamlit para a camada analítica:** a análise já está em Python (pandas, scikit-learn, statsmodels), então o Streamlit publica o processo completo, com interação, sem reescrever nada em outra linguagem. Como os dados são simulados, publicar não expõe ninguém. Entre as ferramentas citadas no enunciado, é a única que mostra resíduos, curvas ROC e precisão-recall e um limiar ajustável sem gambiarra.

**Por que não Power BI ou Looker:** seriam uma terceira cópia dos números, montada à mão, sem os modelos; e não acrescentam nada que o Painel (para o lojista) ou o Streamlit (para a análise) já não façam.

### Estrutura do app Streamlit

| Página | Conteúdo | Interação |
|---|---|---|
| Início | o que é a Atria, perguntas de análise e caminho dos dados | — |
| Preparação dos dados | linhas em cada passo da limpeza, log, checagens, transformações | — |
| Análise exploratória | canais, tempo, distribuição, atendimento, posts | loja, período, mês/semana, escala, canal |
| Segmentos de clientes | k-means + PCA, silhueta e perfis | loja, período, número de grupos |
| Regressão | dispersão + tendência, resíduos, QQ-plot, HC3 e VIF; logística | loja, período, variável, cenário da curva |
| Classificadores | matriz de confusão, métricas, ROC e precisão-recall dos dois modelos | limiar de decisão |
| Efeito Atria | loja × controle com data de adoção; diferença em diferenças | indicador, loja |

Os filtros ficam na barra lateral e valem para as páginas exploratórias. Cada página termina com uma caixa de leitura que explica o resultado, como no Painel. As cores seguem a identidade da Atria (verde e lilás primeiro), e a paleta de 5 cores foi validada para daltonismo sobre o fundo escuro do app.

## 2. Arquitetura da publicação do Painel

```text
analise/gen/*.py  ──► JSON agregados ──► src/main/resources/analise/*.json
 (Python: simula,         (export_painel.py)
  limpa, modela)
                                             │
                                             ▼
                          Spring Boot: AnaliseRepository (memória)
                                   PainelService (agrega por período/plataforma/canal,
                                                  escreve a frase de leitura,
                                                  aplica o modelo de conversa em Java)
                                   PainelController  /api/painel/*
                                             │  JSON
                                             ▼
                          Front-end: pages/painel.js + components/graficos.js (SVG)
                                             │
                                             ▼
                          Docker ──► Render (https://<serviço>.onrender.com)
```

### Endpoints do Painel

| Rota | Seção que alimenta |
|---|---|
| `GET /api/painel/meta` | data de referência, primeiro dia com dados, plataformas e períodos disponíveis |
| `GET /api/painel/resumo?periodo=&plataforma=` | KPIs de ontem e do período |
| `GET /api/painel/serie?periodo=&plataforma=` | linha de receita e lucro |
| `GET /api/painel/canais` | receita, margem e tabela por plataforma |
| `GET /api/painel/atendimento?canal=` | conversão por tempo de resposta, % em até 1 h por semana |
| `GET /api/painel/posts` | conversas por formato e por faixa de salvamentos |
| `GET /api/painel/clientes` | novos × recorrentes, omnichannel, cidades |
| `GET /api/painel/reputacao` | nível de reputação por marketplace |
| `GET /api/painel/pendencias` | mensagens paradas (com chance de venda), pedidos e reclamações |
| `GET /api/painel/modelos` | resultado dos classificadores em linguagem simples |
| `GET /api/painel/efeito-atria` | séries e comparação antes/depois |

## 3. Organização visual do Painel

### Lugar no app

O Painel é o 2º item do menu lateral (Home, **Painel**, Clientes, Alertas, Riscos, Conexões, Relatórios). A Home resume o dia; o Painel aprofunda.

### Ordem das seções: da urgência para o contexto

A ordem segue a pergunta que o lojista faz ao abrir a tela, e não a ordem da análise:

| # | Seção | Pergunta do lojista | Por que nessa posição |
|---|---|---|---|
| 1 | O que precisa de mim agora | “O que eu faço primeiro?” | Ação imediata vem antes de qualquer análise. |
| 2 | Como foi ontem e o período | “Fui bem?” | KPIs com comparação; é a leitura de 10 segundos. |
| 3 | Onde estou ganhando e onde estou perdendo | “Onde vale vender?” | Receita × margem por canal. |
| 4 | Canais de relacionamento | “Meu atendimento e meus posts estão funcionando?” | Conversão por tempo de resposta e posts. |
| 5 | Reputação nos marketplaces | “Corro risco de punição?” | Nível por marketplace. |
| 6 | Quem são meus clientes | “Quem compra de mim?” | Novos, recorrentes, omnichannel, cidades. |
| 7 | Efeito Atria | “A Atria está valendo a pena?” | Prova de valor; mais longa, fica depois do operacional. |
| 8 | Bastidores: o que o histórico ensina | “Por que a fila está nessa ordem?” | Explica os modelos para quem quiser saber. |
| 9 | Conformidade e LGPD | “Estou em dia com a lei?” | Liga o Painel ao resto do produto. |

### Padrão de cada seção

Todas as seções seguem o mesmo esqueleto, para que o leitor aprenda a ler uma vez:

1. **Título em forma de pergunta ou de afirmação** (“Onde estou ganhando e onde estou perdendo”), com o período em texto pequeno logo abaixo.
2. **Gráficos** com rótulo de valor direto (sem obrigar a ler o eixo).
3. **Caixa de leitura** (fundo lilás) com a interpretação em uma ou duas frases, calculada a partir dos dados.

### Navegação e filtros

- **Atalhos em chips** no topo levam a cada seção (O que precisa de mim, Ontem e período, Ganhos e perdas, Atendimento, Reputação, Clientes, Efeito Atria, Modelos).
- **Plataforma de venda** (seletor no canto superior direito): recalcula KPIs, série e seções que dependem de vendas.
- **Período** (chips 7, 30, 60, 120 dias, 12 meses, todo o histórico): só na seção “Como foi ontem e o período”. As outras seções ficam fixas em 30 dias, para que um filtro não mude a tela inteira sem o lojista perceber.
- **Canal de atendimento** (Todos, WhatsApp, Instagram): só em “Canais de relacionamento”.

### Hierarquia, contraste e acessibilidade

- Tipografia Inter na escala do Figma (títulos 24/20/18, texto base 14).
- Tema escuro por padrão e tema claro no botão “Modo claro”; as cores dos gráficos vêm de variáveis CSS e trocam junto.
- Variação nos KPIs com **cor + seta + sinal** (▲ +6,4%), nunca só cor.
- Botões de filtro com `aria-pressed`, grupos com `aria-label`, e pontos dos gráficos com `<title>` (aparece ao passar o mouse e é lido por leitor de tela).
- Estados vazios explícitos (“Nenhum post neste período.”) em vez de gráfico em branco.

## 4. Publicação

**Streamlit:** passo a passo em [`analise/streamlit/README.md`](../../analise/streamlit/README.md) (Community Cloud, arquivo principal `analise/streamlit/app.py`).

**Painel (Render):** o guia passo a passo está em [`docs/hospedagem.md`](../hospedagem.md). Em resumo:

- `Dockerfile` compila o app e o sobe; o serviço usa a porta da variável `PORT`.
- No Render: Web Service do repositório, runtime Docker, health check em `/api/health`.
- Cada envio para a branch configurada publica de novo sozinho.
- Plano gratuito para testes (desliga após 15 min sem acesso); plano pago só nos dias de sessão com usuários.
- **Atenção:** o `Dockerfile` hoje liga o modo roteiro (`SPRING_PROFILES_ACTIVE=roteiro`), feito para o teste com usuários. O Painel funciona igual nos dois modos, porque lê os JSON de `analise/`. Para a apresentação pública com os dados normais da demonstração, basta criar a variável `SPRING_PROFILES_ACTIVE=default` no Render (ou trocar a linha no `Dockerfile`).
