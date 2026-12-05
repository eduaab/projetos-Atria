// Alterna entre o modo escuro (padrão do design system) e o modo claro.
// A escolha fica salva no navegador; o index.html aplica o tema antes de desenhar a página.
const CHAVE = 'atria-tema';

const SOL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
const LUA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';

export function temaAtual() {
    return document.documentElement.dataset.tema === 'claro' ? 'claro' : 'escuro';
}

function aplicar(tema) {
    if (tema === 'claro') document.documentElement.dataset.tema = 'claro';
    else delete document.documentElement.dataset.tema;
    try { localStorage.setItem(CHAVE, tema); } catch (e) { /* navegador sem armazenamento: vale só nesta aba */ }
}

function desenhar(botao) {
    const claro = temaAtual() === 'claro';
    // O botão mostra para onde ele leva.
    botao.innerHTML = `${claro ? LUA : SOL}<span>${claro ? 'Modo escuro' : 'Modo claro'}</span>`;
    botao.setAttribute('aria-label', claro ? 'Mudar para o modo escuro' : 'Mudar para o modo claro');
    botao.title = botao.getAttribute('aria-label');
}

export function iniciarBotaoTema(botao) {
    if (!botao) return;
    desenhar(botao);
    botao.addEventListener('click', () => {
        aplicar(temaAtual() === 'claro' ? 'escuro' : 'claro');
        desenhar(botao);
    });
}
