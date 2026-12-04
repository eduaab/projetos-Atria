package br.com.atria.config;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneId;

/**
 * Relógio do modo roteiro: começa numa data e hora fixas e anda normalmente a partir delas.
 * {@link #reiniciar()} volta ao ponto de partida, para cada participante do teste ver as mesmas datas.
 */
public class RelogioSimulado extends Clock {
    private final Clock sistema;
    private final LocalDateTime inicio;
    private volatile Duration deslocamento;

    public RelogioSimulado(ZoneId fuso, LocalDateTime inicio) {
        this.sistema = Clock.system(fuso);
        this.inicio = inicio;
        reiniciar();
    }

    public final void reiniciar() {
        deslocamento = Duration.between(LocalDateTime.now(sistema), inicio);
    }

    public LocalDateTime getInicio() {
        return inicio;
    }

    @Override
    public ZoneId getZone() {
        return sistema.getZone();
    }

    @Override
    public Clock withZone(ZoneId zona) {
        return Clock.offset(Clock.system(zona), deslocamento);
    }

    @Override
    public Instant instant() {
        return sistema.instant().plus(deslocamento);
    }
}
