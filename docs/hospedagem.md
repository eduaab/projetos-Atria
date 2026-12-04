# Hospedar a Atria para o teste com usuários

Objetivo: deixar o modo roteiro num endereço na internet, para a equipe de design conduzir as sessões
sem depender do computador de ninguém. Este guia usa o **Render** (render.com). O mesmo `Dockerfile` funciona
em outros serviços que rodam contêineres, como Railway e Fly.io.

## O que já está pronto no projeto (branch `modo-roteiro`)

- `Dockerfile`: compila o app e o liga **já no modo roteiro** (variável `SPRING_PROFILES_ACTIVE=roteiro`).
- `.dockerignore`: deixa de fora o que não precisa ir para o servidor.
- O app usa a porta que o serviço informar (variável `PORT`).
- Testado localmente: o pacote sobe no modo roteiro, com 512 MB de memória, e responde na porta informada.

## Antes de começar

1. A branch `modo-roteiro` precisa estar no GitHub, na fork `darciayres/projetos-Atria`
   (é a fork, não o repositório da equipe de CC).
2. Uma conta no Render. Dá para entrar com a conta do GitHub.

## Escolher o plano

| | Gratuito | Pago (o mais simples) |
|---|---|---|
| Desliga sozinho | Depois de **15 minutos sem nenhum acesso**. Volta no próximo acesso, levando até 1 minuto. | Não desliga |
| Reinícios | O Render pode reiniciar o serviço a qualquer momento | Só quando alguém pede |
| Custo | Zero | Cobrado pelo tempo em que o serviço existe; ver preço atual em render.com/pricing |

**Por que isso importa no teste:** na Tarefa 1 o participante só olha a tela, sem clicar. Somando o aquecimento,
podem passar 15 minutos sem nenhum acesso ao servidor. No plano gratuito, ele desligaria no meio da sessão, e o
próximo clique demoraria até 1 minuto (os dados voltariam ao início). Cada vez que o servidor desliga ou reinicia,
os dados voltam ao início do roteiro.

**Recomendação:** plano gratuito para o teste piloto; plano pago só durante os dias das sessões, e depois
apagar o serviço (ou voltar para o gratuito) para parar a cobrança.

## Passo a passo no Render

1. No painel do Render, crie um novo **Web Service**.
2. Conecte a conta do GitHub e escolha o repositório `darciayres/projetos-Atria`.
   (Se a fork for pública, também dá para colar o endereço do repositório.)
3. Preencha:
   - **Branch:** `modo-roteiro`
   - **Language / Runtime:** Docker (o Render reconhece o `Dockerfile` sozinho)
   - **Name:** por exemplo `atria-roteiro` (vira parte do endereço: `https://atria-roteiro.onrender.com`)
   - **Region:** a mais próxima do Brasil que aparecer na lista
   - **Instance type:** o plano escolhido acima
4. Em **Advanced**, se houver o campo **Health Check Path**, preencha `/api/health`.
   Não precisa criar variáveis de ambiente: o `Dockerfile` já liga o modo roteiro.
5. Crie o serviço. A primeira publicação leva alguns minutos (o Render compila o projeto).
   Quando terminar, o status fica "Live" e o endereço aparece no topo da página.
6. Abra o endereço e confira: a Home diz "Bom dia!", o calendário está em outubro de 2026 e o primeiro aviso é o do
   Paulo Roberto Sales.

Cada vez que algo novo for enviado para a branch `modo-roteiro` no GitHub, o Render publica de novo sozinho.

## No dia das sessões

Endereços (troque `atria-roteiro` pelo nome escolhido):

- Home, para o participante: `https://atria-roteiro.onrender.com/#/home`
- Página do moderador: `https://atria-roteiro.onrender.com/#/moderador`

Antes de cada participante:

1. O moderador abre a página do moderador (no plano gratuito, uns minutos antes, para o servidor acordar).
2. Clica em **Reiniciar dados do teste**, confirma e espera a mensagem.
3. Manda para o participante só o link da **Home**. Ele abre no próprio computador, com a janela maximizada,
   e compartilha a tela na chamada.

Cuidados:

- **Uma sessão por vez.** Todos usam os mesmos dados: uma exclusão feita numa sessão aparece na outra.
  Para sessões simultâneas, crie um serviço para cada moderador (por exemplo `atria-roteiro-1` e `atria-roteiro-2`).
- O link é público, mas só tem dados fictícios. Mesmo assim, não divulgue fora da equipe e dos participantes.
- A página do moderador não tem senha. Por isso, mande ao participante só o link da Home.

## Se algo der errado

- **Página não abre ou demora:** no plano gratuito, o servidor pode estar acordando. Espere 1 minuto e recarregue.
- **Dados estranhos (Roberto sumiu, avisos diferentes):** reinicie pela página do moderador.
- **Publicação falhou no Render:** a aba "Logs" do serviço mostra o erro. O mais comum é a branch errada.
