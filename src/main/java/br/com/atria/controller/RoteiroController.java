package br.com.atria.controller;

import br.com.atria.dto.response.RoteiroResponse;
import br.com.atria.seed.CargaRoteiroTeste;
import br.com.atria.seed.ReinicioRoteiro;
import org.springframework.context.annotation.Profile;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.Clock;
import java.time.LocalDateTime;

/** Só existe no modo roteiro (fora dele, estas rotas devolvem 404). Usado pela página do moderador. */
@RestController
@RequestMapping("/api/roteiro")
@Profile(CargaRoteiroTeste.PERFIL)
public class RoteiroController {
    private final ReinicioRoteiro reinicio;
    private final Clock clock;

    public RoteiroController(ReinicioRoteiro reinicio, Clock clock) {
        this.reinicio = reinicio;
        this.clock = clock;
    }

    @GetMapping
    public RoteiroResponse situacao() {
        return new RoteiroResponse(true, LocalDateTime.now(clock));
    }

    @PostMapping("/reiniciar")
    public RoteiroResponse reiniciar() {
        return new RoteiroResponse(true, reinicio.reiniciar());
    }
}
