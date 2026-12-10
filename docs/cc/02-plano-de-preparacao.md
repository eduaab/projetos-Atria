# Entregável 2 · Plano de preparação dos dados

Como os dados saem da origem e chegam prontos para a análise e para o Painel: fontes, formatos, limpeza, normalização e transformações, com a justificativa de cada etapa pelas características das variáveis.

O código está em `analise/gen/`. O resultado de cada passo fica registrado em `analise/docs/log_preparacao.csv`, e as checagens finais em `analise/docs/checagens_qualidade.json`.

## 1. Fontes de dados

| Tipo | Usamos? | Por quê |
|---|---|---|
| **Simulados** | **Sim, todas as tabelas** | A Atria ainda não tem lojistas reais conectados, e dados de vendas, clientes e conversas são pessoais (LGPD). Um produto de governança de dados não poderia começar usando dados de clientes sem consentimento. |
| Abertos | Não como fonte direta | Não existe base aberta que junte pedidos, conversas e posts da mesma loja. Usamos conhecimento público só para calibrar hipóteses (faixas de comissão, eventos do calendário de moda). |
| Próprios | Não nesta etapa | Entram quando houver integração real com as APIs das plataformas. O pipeline de limpeza já foi escrito para esse momento. |

A simulação não é aleatória: `gen_world.py` planta **efeitos conhecidos, com ruído**, para que a análise tenha algo real a encontrar e para que possamos conferir se os métodos recuperam o que foi plantado:

1. sazonalidade (Dia das Mães, Namorados, Black Friday, Natal, 9.9, 10.10, 11.11, 12.12);
2. economia diferente por canal (taxas, frete, devoluções);
3. tempo de primeira resposta → chance de a conversa virar pedido;
4. salvamentos e compartilhamentos do post → conversas em 48 h;
5. atraso no envio → cancelamento e reclamação; reputação semanal → demanda;
6. cliente omnichannel (~20%) compra mais e volta mais;
7. adoção escalonada da Atria em 3 lojas e 1 loja de controle que nunca adota.

As taxas e fretes são **hipóteses de simulação**, não valores oficiais das plataformas. Tudo usa semente fixa (`SEED = 20261121`): quem roda os scripts recebe os mesmos dados.

## 2. Formatos disponíveis

Para que a limpeza fosse um exercício de verdade, `export_raw.py` “suja” os dados como fariam as exportações reais de cada plataforma. Esta é a camada bruta (*staging*, `data/raw`):

| Arquivo | Linhas | Problemas presentes, como nas exportações reais |
|---|---|---|
| `pedidos_export.csv` | 32.050 | Shopee e Shein exportam valores como texto `"R$ 1.234,56"`; cada plataforma tem seus próprios nomes de status (20 nomes diferentes); marketplaces em UTC ISO-8601, Nuvemshop em `dd/mm/aaaa` no horário local; desconto ausente em ~8% das linhas; webhooks reenviados e linhas repetidas; 30 pedidos com cliente inexistente |
| `clientes_export.csv` | 19.506 | e-mail em caixa alta e baixa; cidade sem padrão de maiúsculas; telefone em dois formatos; a mesma pessoa cadastrada duas vezes por ter comprado em dois canais |
| `conversas_export.csv` | 47.309 | tempo de resposta em texto com unidades misturadas (`"12min"`, `"720s"`); valores negativos e absurdos (relógio errado, fila travada) |

O destino é o modelo **estrela** (`data/core`, esquema em `analise/docs/schema_postgres.sql`): dimensões de loja, plataforma, cliente, produto e calendário, e fatos de pedido, item, conversa, post, reclamação, pendência e reputação semanal. Todos os arquivos são CSV; o Painel lê um JSON agregado (seção 5).

## 3. Limpeza (`prep.py`)

Cada linha abaixo é um passo do log, com a decisão e o motivo ligado ao tipo de variável.

| Tabela | Passo | Linhas | Variável e justificativa |
|---|---|---|---|
| pedidos | Remover linhas 100% repetidas | 32.050 → 31.421 (−629) | Linha idêntica é erro de exportação e não traz informação; manter inflaria receita e contagens. |
| pedidos | Remover `pedido_id` repetido (reenvio de webhook) | sem novas remoções | O identificador é chave primária: um pedido só pode existir uma vez. Mantemos a primeira ocorrência. |
| pedidos | Converter `"R$ 1.234,56"` em número | 39.335 valores convertidos | Variável **numérica contínua** gravada como texto com separadores brasileiros. Sem conversão, não dá para somar nem comparar. |
| pedidos | Padronizar status: 20 nomes → 5 estados | — | Variável **categórica nominal** com vocabulário diferente por plataforma. Um vocabulário único (`PENDENTE_ENVIO`, `EM_TRANSITO`, `ENTREGUE`, `CANCELADO`, `DEVOLVIDO`) permite comparar canais. O script falha se algum nome ficar sem mapeamento. |
| pedidos | Datas de UTC para horário local, formato único | — | Variável **temporal**. Um pedido às 22h em Recife aparece como 01h do dia seguinte em UTC: sem a conversão, a análise por dia e por hora ficaria errada. |
| pedidos | Desconto ausente → 0 | 2.538 nulos | Aqui o nulo **tem significado** (o campo não é enviado quando não há desconto), então preencher com zero é correto. Não é um caso de imputação por média. |
| clientes | Normalizar e-mail (minúsculas), cidade (Title Case), telefone (só dígitos) | — | Variáveis **textuais de identificação**. A normalização é o que permite reconhecer a mesma pessoa em fontes diferentes. |
| clientes | Unificar a mesma pessoa cadastrada em dois canais | 19.506 → 17.045 (−2.461) | É o problema central da Atria (identidade espalhada). Sem a unificação, um cliente omnichannel contaria como dois clientes de uma compra cada. |
| pedidos | Remover pedidos com cliente inexistente | 31.421 → 31.391 (−30) | Chave estrangeira quebrada: sem cadastro não há como analisar comportamento do cliente. O volume é pequeno (0,1%) e está registrado. |
| conversas | `"12min"` e `"720s"` → minutos | — | Variável **numérica contínua** com unidade mista. |
| conversas | Tempos negativos ou acima de 10 dias → nulo | 25 valores | Valores impossíveis. Viram nulo, e não zero nem o teto, porque qualquer valor inventado distorceria a relação com a conversão. Conversa sem resposta continua nula, que é o estado real. |

### Checagens de qualidade depois da limpeza

| Checagem | Resultado |
|---|---|
| `pedido_id` único | sim |
| Valores negativos | 0 |
| Envio antes do pedido / entrega antes do envio | 0 / 0 |
| Pedidos com cliente órfão | 0 |
| Diferença de receita entre os dados limpos e a “verdade” da simulação | −R$ 4.752,66 (os 30 pedidos órfãos removidos; ~0,08% da receita) |

Comparar com a verdade é uma vantagem dos dados simulados: provamos que a limpeza não perdeu nem inventou receita além do que foi decidido.

**Qual camada a análise usa.** A limpeza cobre as três tabelas que chegam “sujas” (pedidos, clientes e conversas) e produz `data/clean`. Como as checagens mostram que o resultado limpo bate com o modelo estrela (`data/core`), a não ser pelos 30 pedidos órfãos removidos, os notebooks e o Painel leem o modelo estrela, que também tem as tabelas sem versão bruta (posts, reclamações, pendências, reputação). Quando houver dados reais, o `prep.py` passa a ser a porta de entrada do modelo estrela.

## 4. Transformações para análise e modelos

| Transformação | Onde | Variável | Justificativa |
|---|---|---|---|
| `log1p` do tempo de resposta | EDA, regressão, classificadores | tempo até a 1ª resposta (min) | Assimetria forte (de segundos a dias). O efeito sobre a conversão é proporcional (dobrar o tempo pesa igual em qualquer ponto), o que o log representa bem. O `+1` evita log de zero. |
| `log1p` de pedidos, gasto e ticket | segmentos de clientes | contagens e valores monetários | Caudas longas: sem log, poucos clientes muito grandes dominariam as distâncias do k-means. |
| Ticket em log10 (só visual) | EDA | valor do pedido | Mostra a forma da distribuição sem a cauda esmagar o histograma. |
| `StandardScaler` (média 0, desvio 1) | k-means, PCA, classificadores | todas as numéricas | k-means e PCA usam distância e variância: sem padronizar, a variável de maior unidade (reais) dominaria a de dias. Na logística, deixa os coeficientes comparáveis entre si. |
| `OneHotEncoder` | classificadores | intenção, canal, categoria | Variáveis **nominais** sem ordem; codificar como 1, 2, 3 criaria uma ordem falsa. |
| Variáveis indicadoras (`noite`, `origem_post`, `tem_evento`) | regressão, classificadores | hora, origem, calendário | Transformam informação em sim/não onde o efeito esperado é de limiar. |
| Soma salvamentos + compartilhamentos | regressão de posts | engajamento | As duas medem intenção de voltar ao produto; juntas reduzem ruído. Curtidas ficam à parte, porque acompanham sobretudo o alcance (VIF 16,6). |
| Agregação semanal e mensal | Painel, efeito Atria | séries diárias | O ruído diário esconde a tendência; a semana também elimina o efeito dia útil × fim de semana. |
| Recência, frequência, gasto (RFM) por cliente | segmentos | pedidos | Muda o grão de pedido para cliente, que é a unidade da pergunta P5. |

### Cuidados contra vazamento de informação

- **Divisão temporal** nos classificadores: treino até junho de 2026, teste depois. Uma divisão aleatória misturaria futuro e passado.
- O padronizador e o codificador são ajustados **só no treino**, dentro de um `Pipeline`.
- Só entram variáveis conhecidas **no momento da decisão**: na primeira resposta (modelo de conversa) e no despacho (modelo de reclamação).

## 5. Do notebook para o Painel

`export_painel.py` gera os JSON agregados que o app lê de `src/main/resources/analise` (diário, clientes, pedidos por cliente, atendimento, posts, reputação, efeito semanal, efeito DiD, modelos, regressão, pendências). O modelo de conversa exportado (`modelo_conversa.json`) é recalculado em Java dentro da Atria, e o teste `ModeloConversaTest` confere o resultado do Java contra o do Python.

## 6. Como reproduzir

Na pasta `analise/`:

```bash
python gen/gen_world.py      # mundo simulado
python gen/gen_tables.py     # modelo estrela -> data/core
python gen/export_raw.py     # exportações sujas -> data/raw
python gen/prep.py           # limpeza -> data/clean + log + checagens
python gen/make_nbs.py       # recria os notebooks
cd notebooks && jupyter nbconvert --to notebook --execute --inplace *.ipynb
```

As pastas `data/` e `out/` não vão para o git: os scripts as recriam iguais.
