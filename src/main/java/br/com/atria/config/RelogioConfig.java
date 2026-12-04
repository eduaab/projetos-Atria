package br.com.atria.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.time.Clock;
import java.time.Duration;
import java.time.LocalDateTime;
import java.time.ZoneId;

@Configuration
public class RelogioConfig {

    /**
     * Relógio do sistema no fuso da loja. Com {@code atria.data-simulada} preenchida (modo roteiro), o relógio
     * começa nessa data e hora e anda normalmente a partir dela, para cada sessão de teste ver as mesmas datas.
     */
    @Bean
    public Clock clock(AtriaProperties propriedades, @Value("${atria.data-simulada:}") String dataSimulada) {
        String fuso = propriedades.fusoHorario() != null
                ? propriedades.fusoHorario()
                : "America/Sao_Paulo";
        Clock sistema = Clock.system(ZoneId.of(fuso));
        if (dataSimulada == null || dataSimulada.isBlank()) return sistema;
        Duration deslocamento = Duration.between(LocalDateTime.now(sistema), LocalDateTime.parse(dataSimulada.trim()));
        return Clock.offset(sistema, deslocamento);
    }
}
