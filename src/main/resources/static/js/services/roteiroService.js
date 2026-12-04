import { get, post } from '../core/api.js';

/** Modo roteiro (teste com usuários). Fora dele, as rotas respondem 404. */
export const obterRoteiro = () => get('/roteiro');
export const reiniciarRoteiro = () => post('/roteiro/reiniciar');
