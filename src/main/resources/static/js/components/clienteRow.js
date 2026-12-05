import { html } from '../core/dom.js';
import { plural } from '../core/format.js';

/** Iniciais do avatar (componente Avatar "Letter" do Figma): primeira letra do primeiro e do último nome. */
export function iniciais(nome = '') {
    // Só palavras com letra: "Titular anonimizado #1" vira "TA", e não "T#".
    const partes = nome.trim().split(/\s+/).filter(p => /\p{L}/u.test(p));
    if (!partes.length) return '';
    const primeira = partes[0][0];
    const ultima = partes.length > 1 ? partes[partes.length - 1][0] : '';
    return (primeira + ultima).toUpperCase();
}

export function linhaCliente(titular) {
    return html`
        <div class="linha-branca linha-branca--pilula">
            <div class="linha-branca__principal">
                <span class="avatar avatar--escuro" aria-hidden="true">${iniciais(titular.nome)}</span>
                <div class="linha-branca__textos">
                    <strong>${titular.nome}</strong>
                    <span>CPF: ${titular.cpfMascarado} · ${titular.email}</span>
                    <span>${titular.telefone} · ${plural(titular.quantidadePlataformas, 'plataforma', 'plataformas')}</span>
                </div>
            </div>
            <div class="linha-branca__lado">
                ${titular.possuiSolicitacaoAberta ? html`<span class="badge badge--alta">Solicitação aberta</span>` : ''}
                <button class="botao botao--primario botao--pequeno" data-acao="ver-titular" data-id="${titular.id}">Visualizar</button>
            </div>
        </div>`;
}
