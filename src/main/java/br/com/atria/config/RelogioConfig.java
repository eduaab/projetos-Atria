package br.com.atria.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.time.Clock;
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
        if (dataSimulada == null || dataSimulada.isBlank()) return Clock.system(ZoneId.of(fuso));
        return new RelogioSimulado(ZoneId.of(fuso), LocalDateTime.parse(dataSimulada.trim()));
    }
}
