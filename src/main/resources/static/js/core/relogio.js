/**
 * "Agora" da Atria segundo o servidor. No modo roteiro o servidor finge outra data (23/10/2026), e a Home
 * (saudação, calendário) e os "há X minutos" precisam seguir essa data, não o relógio do computador.
 * Fora do modo roteiro a diferença é de segundos e é ignorada.
 */
const TOLERANCIA_MS = 5 * 60 * 1000;
let deslocamento = 0;

export const agora = () => new Date(Date.now() + deslocamento);

export async function sincronizarRelogio() {
    try {
        const resposta = await fetch('/api/health', { cache: 'no-store' });
        if (!resposta.ok) return;
        const { verificadoEm } = await resposta.json();
        const diferenca = new Date(verificadoEm).getTime() - Date.now();
        if (Math.abs(diferenca) > TOLERANCIA_MS) deslocamento = diferenca;
    } catch {
        // Sem servidor, fica o relógio do computador; as telas já avisam do erro de conexão.
    }
}
