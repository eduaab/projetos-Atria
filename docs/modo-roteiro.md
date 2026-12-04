# Modo roteiro — registro das mudanças

Branch: `modo-roteiro` (fork `darciayres/projetos-Atria`), criada a partir de `design-system`.
Ainda não foi enviada para o GitHub nem para a equipe de CC.

## Por que existe

O "Roteiro de teste com usuários — Atria" descreve uma Home e um perfil de cliente com dados exatos:
quais alertas aparecem, em que ordem, com quais prazos, e um pedido de exclusão com protocolo e data fixos.
Os dados fictícios da demonstração mudam de acordo com o dia e geram protocolos aleatórios, então não batiam
com o roteiro. O modo roteiro é um segundo conjunto de dados, com data fixa, ligado só quando pedido.

Esta branch mexe em arquivos que, pelo `CLAUDE.md`, são da equipe de Ciência da Computação (`src/main/java`,
`src/test`, `static/js/core` e regras de página). Foi uma exceção combinada para o teste com usuários.
**Nada disto deve entrar na `main` sem a revisão da equipe de CC.**

## Como usar

```
mvn spring-boot:run "-Dspring-boot.run.profiles=roteiro"
```

- O app começa em **23/10/2026, 09:30**, e o relógio anda normalmente a partir daí.
- Os dados ficam só na memória do servidor. Fechar e abrir a página não volta nada ao início.
- **Entre um participante e outro:** abrir `/#/moderador` (por exemplo `http://localhost:8080/#/moderador`) e clicar em
  "Reiniciar dados do teste". Isso apaga o que foi feito, volta o relógio para 23/10/2026, 09:30 e recarrega os dados
  do roteiro, sem desligar o servidor. A página não aparece no menu; fora do modo roteiro ela só mostra um aviso.
- Sem `-Dspring-boot.run.profiles=roteiro`, o app sobe com os dados de sempre.

### O que o participante vê

Quadro de avisos da Home, de cima para baixo:

| # | Aviso | Quem · onde | Sinal na tela |
|---|---|---|---|
| 1 | Prazo LGPD: Exclusão de dados | Paulo Roberto Sales · WhatsApp | Prioridade alta · Venceu há 25 dias |
| 2 | Acesso não revogado de ex-funcionário | Patrícia Lima · Mercado Livre | Prioridade alta · 30 clientes afetados |
| 3 | Reclamação não atendida no WhatsApp | Larissa Gomes Teixeira · WhatsApp | Prioridade alta |
| 4 | Pedido não enviado na Nuvemshop | Priscila Andrade Moraes · Nuvemshop | Prioridade média · Em análise |
| 5 | Prazo LGPD: Portabilidade | Gabriela Nunes Pacheco · E-mail | Prioridade baixa · Vence em 9 dias |

Cards do topo: 34 clientes, 4 plataformas conectadas, 3 solicitações em aberto, 3 alertas de prioridade alta.

Tarefa 2: Roberto Lucas Almeida tem a solicitação **ATR-4K8Q2M7T** (Exclusão de dados, via Instagram, aberta em
12/10/2026, vence em 4 dias, pendente), com dados no WhatsApp, Instagram, TikTok Shop e Nuvemshop.
O pedido dele entra depois da última varredura de alertas, por isso não aparece no Quadro de avisos:
o participante precisa achá-lo pela busca ou pela lista de Clientes.

## Mudanças na parte da equipe de CC

A coluna "Modo normal" diz se a mudança também altera o app fora do modo roteiro.

| Arquivo | O que mudou | Modo normal |
|---|---|---|
| `config/RelogioConfig.java` | Lê `atria.data-simulada`. Se preenchida, o `Clock` começa nessa data e anda a partir dela (`Clock.offset`). | Não muda (a propriedade fica vazia) |
| `resources/application-roteiro.properties` | Novo. Define `atria.data-simulada=2026-10-23T09:30:00`. | Não muda |
| `seed/CargaDadosFicticios.java` | Ganhou `@Profile("!roteiro")`: não roda no modo roteiro. | Não muda |
| `seed/CargaRoteiroTeste.java` | Novo. Dados do roteiro: 34 clientes (30 no Mercado Livre), ex-funcionária com acesso ativo, duas pendências, três solicitações abertas com protocolos fixos, histórico resolvido para a tela Riscos. O pedido do Roberto é aberto depois da varredura. | Não muda |
| `service/AlertaService.java` | **Ordem dos alertas:** dentro da mesma prioridade, o que espera há mais tempo vem antes (antes: o mais recente vinha antes). Também passa à resposta o nome de quem tem o acesso indevido e o canal da solicitação. | **Muda** a ordem na Home e na Central de alertas |
| `dto/response/AlertaResponse.java` | Dois campos novos no fim: `responsavelNome` (alertas de acesso) e `canalDescricao` (alertas de prazo LGPD). | A API ganha dois campos; nada foi removido |
| `mapper/AlertaMapper.java` | Recebe e repassa os dois campos novos. | Acompanha o item acima |
| `static/js/core/format.js` | `textoPrazo`: "Vencido há N dias" virou **"Venceu há N dias"** e "Prazo: N dias" virou **"Vence em N dias"**, como no roteiro. | **Muda** o texto de prazo em todas as telas (cards, badges, tabelas) |
| `static/js/core/relogio.js` | Novo. Pergunta a hora ao servidor (`/api/health`) uma vez, ao abrir o app, e usa a hora dele se a diferença passar de 5 minutos. | Na prática não muda (uma chamada a mais ao abrir) |
| `static/js/main.js` | Espera o `sincronizarRelogio()` antes de iniciar as rotas. | Idem |
| `static/js/pages/home.js` | Saudação ("Bom dia!") e mês inicial do calendário usam a hora do servidor, não a do computador. | Não muda quando os relógios batem |
| `config/RelogioSimulado.java` | Novo. Relógio do modo roteiro que pode voltar à data simulada (usado pelo reinício). | Não muda |
| `repository/memoria/RepositorioMemoria.java` | Novo método `limpar()`: apaga os dados e volta a contagem de IDs para 1. Só o reinício do roteiro chama. | Não muda |
| `seed/ReinicioRoteiro.java` | Novo. Limpa todos os repositórios, volta o relógio e roda de novo a carga do roteiro. | Não muda |
| `controller/RoteiroController.java` | Novo, só no modo roteiro: `GET /api/roteiro` (situação) e `POST /api/roteiro/reiniciar`. Fora do modo roteiro as rotas não existem (404). | Não muda |
| `dto/response/RoteiroResponse.java` | Novo. Resposta das rotas acima. | Não muda |
| `static/js/main.js` | Também registra a rota `#/moderador`, fora do menu. | A rota existe, mas só mostra um aviso |
| `test/.../ModoRoteiroIntegracaoTest.java` | Novo. Sobe o app no modo roteiro e confere a ordem do Quadro de avisos, os números e o pedido do Roberto; exclui o Roberto, reinicia e confere que tudo voltou. | — |
| `test/.../controller/AlertaControllerTest.java` | Ajustado ao `AlertaResponse` com dois campos a mais. | — |

Todos os testes passam (`mvn test`: 119 testes, 0 falhas).

### Para a equipe de CC decidir

1. **Ordem dos alertas.** "O que espera há mais tempo primeiro" foi necessário para seguir o roteiro sem datas
   artificiais. Para valer no app todo, precisa ser aprovado; senão dá para restringir ao modo roteiro.
2. **Texto do prazo** ("Venceu há" / "Vence em"). Mudou em todas as telas. O texto do backend (`FabricaAlertas`)
   já usava "venceu há" e "vence em".
3. **Campos novos no `AlertaResponse`.** São opcionais e ficam no fim do record.
4. **Botão "Executar varredura" (Central de alertas).** No modo roteiro, ele cria o aviso do Roberto. Se um
   participante clicar, a Home muda. Pode valer esconder o botão no modo roteiro.
5. **Rota de reinício sem senha.** Qualquer pessoa que souber o endereço `/#/moderador` pode reiniciar os dados.
   Para um teste com link público por alguns dias, é aceitável; para algo permanente, precisaria de proteção.

## Mudanças de design nesta branch (pasta `static`)

| Arquivo | O que mudou |
|---|---|
| `js/components/alertCard.js` | O card mostra a prioridade sempre, e o prazo junto quando houver ("Prioridade alta · Venceu há 25 dias"). A linha "quem · onde" usa o nome da ex-funcionária e o canal da solicitação. |
| `js/components/calendar.js` | O dia de hoje vem da hora do servidor. |
| `js/pages/moderador.js` e `js/services/roteiroService.js` | Novos. Página do moderador com o botão "Reiniciar dados do teste" (com confirmação) e a lista do que fazer antes de cada participante. |
| `css/components.css` | Estilo `.lista-passos` (lista numerada da página do moderador). |
| `css/components.css` | Caixa de sucesso (exclusão concluída): o ícone de check não tinha tamanho e ocupava a tela inteira; agora tem 32 px. A caixa e a caixa de aviso usam os pares container / on-container. Esta correção também está na branch `design-system`. |

## Hospedagem (teste remoto)

Passo a passo completo em [hospedagem.md](hospedagem.md) (`Dockerfile` já incluído na branch).

- O app é um servidor Java (Spring Boot) com os dados na memória. **Fechar e abrir a página não reinicia nada:**
  os dados ficam no servidor, não no navegador.
- A Vercel não tem Java entre as linguagens oficiais. Mesmo rodando por contêiner, as funções podem desligar
  sozinhas ou rodar em mais de uma cópia, e cada cópia tem os próprios dados. Os dados poderiam voltar ao início
  no meio de uma sessão, ou uma exclusão sumir de uma tela para a outra.
- Melhor um serviço que mantenha **um único servidor ligado** (o app já lê a porta da variável `PORT`), com o modo
  roteiro ligado. O reinício entre participantes é feito pela página `/#/moderador`.
- Como os dados são compartilhados, **só uma sessão por vez** no mesmo servidor. Para sessões ao mesmo tempo,
  seria preciso um servidor para cada moderador.

## Commits

```
12c45df Avisos: 'Venceu há' / 'Vence em', canal da solicitação e nome da ex-funcionária
a9c52a8 Modo roteiro: Quadro de avisos igual ao roteiro
2bd6db2 Avisos mostram prioridade e prazo juntos; telas usam a data do servidor
c360744 Modo roteiro: data simulada (23/10/2026) e dados do teste com usuários
d584328 Caixas de sucesso e aviso: pares container/on-container e ícone de 32px
```
