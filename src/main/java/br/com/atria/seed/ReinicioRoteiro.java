package br.com.atria.seed;

import br.com.atria.config.RelogioSimulado;
import br.com.atria.repository.memoria.RepositorioMemoria;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

import java.time.Clock;
import java.time.LocalDateTime;
import java.util.List;

/**
 * Modo roteiro: volta o app ao estado do início do teste sem desligar o servidor.
 * Apaga os dados em memória, volta o relógio para a data simulada e carrega de novo os dados do roteiro.
 */
@Component
@Profile(CargaRoteiroTeste.PERFIL)
public class ReinicioRoteiro {
    private static final Logger LOG = LoggerFactory.getLogger(ReinicioRoteiro.class);

    private final List<RepositorioMemoria<?>> repositorios;
    private final CargaRoteiroTeste carga;
    private final Clock clock;

    public ReinicioRoteiro(List<RepositorioMemoria<?>> repositorios, CargaRoteiroTeste carga, Clock clock) {
        this.repositorios = repositorios;
        this.carga = carga;
        this.clock = clock;
    }

    public synchronized LocalDateTime reiniciar() {
        if (clock instanceof RelogioSimulado relogio) relogio.reiniciar();
        repositorios.forEach(RepositorioMemoria::limpar);
        carga.run();
        LOG.info("Modo roteiro: dados reiniciados pelo moderador.");
        return LocalDateTime.now(clock);
    }
}
