import { $, comBotaoOcupado, html, on, render } from '../core/dom.js';
import { dataHora } from '../core/format.js';
import { sincronizarRelogio } from '../core/relogio.js';
import { toast } from '../core/toast.js';
import { abrirModal } from '../components/modal.js';
import { estadoVazio } from '../components/emptyState.js';
import { icone } from '../components/icons.js';
import { carregando, estadoErro } from '../components/loading.js';
import { obterRoteiro, reiniciarRoteiro } from '../services/roteiroService.js';

/**
 * Página do moderador do teste com usuários (#/moderador). Não aparece no menu.
 * Só funciona no modo roteiro: reinicia os dados e o relógio sem desligar o servidor.
 */
export default {
    mount(el) {
        render(el, html`
            <header class="cabecalho-pagina"><div><p class="sobretitulo">Teste com usuários</p><h1>Página do moderador</h1>
                <p>Esta página não aparece no menu. Use antes de cada participante.</p></div></header>
            <div id="moderador-conteudo"></div>`);

        const desenhar = situacao => render($('#moderador-conteudo', el), html`
            <section class="painel">
                <h2>Reiniciar os dados do teste</h2>
                <p>Volta tudo ao início do roteiro: o Roberto Lucas Almeida reaparece, os avisos voltam para a Home
                    e o app volta para 23/10/2026, 09:30. Leva poucos segundos.</p>
                <p class="painel__subtitulo">Data e hora no app agora: <strong id="moderador-agora">${dataHora(situacao.agora)}</strong></p>
                <div class="linha-acoes">
                    <button class="botao botao--primario" data-acao="reiniciar">${icone('atualizar')} Reiniciar dados do teste</button>
                    <a class="botao" href="#/home">Abrir a Home</a>
                </div>
            </section>
            <section class="painel">
                <h2>Antes de cada participante</h2>
                <ol class="lista-passos">
                    <li>Reinicie os dados aqui e espere a mensagem de confirmação.</li>
                    <li>Clique em "Abrir a Home". A Tarefa 1 começa na Home, sem nada selecionado.</li>
                    <li>Deixe a janela do navegador larga (1440 px ou mais). Em telas estreitas o menu vira só ícones.</li>
                    <li>Durante o teste, evite o botão "Executar varredura" da Central de alertas: ele coloca o pedido do Roberto na Home.</li>
                </ol>
            </section>`);

        render($('#moderador-conteudo', el), carregando());
        obterRoteiro().then(desenhar).catch(erro => render($('#moderador-conteudo', el), erro.status === 404
            ? estadoVazio('O modo roteiro não está ligado neste servidor, então não há o que reiniciar.', 'alerta')
            : estadoErro(erro.message)));

        on(el, 'click', '[data-acao="reiniciar"]', (evento, botao) => {
            abrirModal({
                titulo: 'Reiniciar os dados do teste?',
                corpo: html`<p>Tudo o que foi feito na Atria desde o último reinício será desfeito,
                    inclusive exclusões. Use só entre um participante e outro.</p>`,
                acoes: [
                    { id: 'cancelar', rotulo: 'Cancelar' },
                    { id: 'confirmar', rotulo: 'Reiniciar dados', classe: 'botao--primario' },
                ],
                aoAgir(acao, modal) {
                    modal.fechar();
                    comBotaoOcupado(botao, 'Reiniciando...', reiniciarRoteiro)
                        .then(async situacao => {
                            await sincronizarRelogio();
                            render($('#moderador-agora', el), dataHora(situacao.agora));
                            toast('Dados do teste reiniciados. Pode abrir a Home.', 'sucesso');
                        })
                        .catch(erro => toast(erro.message, 'erro'));
                },
            });
        });
    },
};
