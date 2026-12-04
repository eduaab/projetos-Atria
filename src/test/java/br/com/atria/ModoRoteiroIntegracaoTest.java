package br.com.atria;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/** Modo roteiro: a Home e o perfil do Roberto mostram o que o "Roteiro de teste com usuários" espera. */
@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("roteiro")
class ModoRoteiroIntegracaoTest {
    @Autowired
    MockMvc mockMvc;

    @Test
    void quadroDeAvisosSegueAOrdemDoRoteiro() throws Exception {
        mockMvc.perform(get("/api/dashboard"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.contadores.alertasAltaPrioridade").value(3))
                .andExpect(jsonPath("$.alertasPrioritarios[0].titularNome").value("Paulo Roberto Sales"))
                .andExpect(jsonPath("$.alertasPrioritarios[0].canalDescricao").value("WhatsApp"))
                .andExpect(jsonPath("$.alertasPrioritarios[0].diasRestantes").value(-25))
                .andExpect(jsonPath("$.alertasPrioritarios[1].tipo").value("ACESSO_NAO_REVOGADO"))
                .andExpect(jsonPath("$.alertasPrioritarios[1].responsavelNome").value("Patrícia Lima"))
                .andExpect(jsonPath("$.alertasPrioritarios[1].plataformaNome").value("Mercado Livre"))
                .andExpect(jsonPath("$.alertasPrioritarios[1].clientesAfetados").value(30))
                .andExpect(jsonPath("$.alertasPrioritarios[2].titularNome").value("Larissa Gomes Teixeira"))
                .andExpect(jsonPath("$.alertasPrioritarios[3].titularNome").value("Priscila Andrade Moraes"))
                .andExpect(jsonPath("$.alertasPrioritarios[3].status").value("EM_ANALISE"))
                .andExpect(jsonPath("$.alertasPrioritarios[4].titularNome").value("Gabriela Nunes Pacheco"))
                .andExpect(jsonPath("$.alertasPrioritarios[4].canalDescricao").value("E-mail"))
                .andExpect(jsonPath("$.alertasPrioritarios[4].diasRestantes").value(9))
                .andExpect(jsonPath("$.alertasPrioritarios[?(@.titularNome == 'Roberto Lucas Almeida')]").isEmpty());
    }

    @Test
    void robertoTemAExclusaoDoRoteiro() throws Exception {
        mockMvc.perform(get("/api/titulares").param("busca", "Roberto Lucas"))
                .andExpect(jsonPath("$[0].nome").value("Roberto Lucas Almeida"));
        mockMvc.perform(get("/api/solicitacoes"))
                .andExpect(jsonPath("$[?(@.protocolo == 'ATR-4K8Q2M7T')].diasRestantes").value(4));
    }

    @Test
    void reinicioDesfazAExclusaoEVoltaAoInicioDoRoteiro() throws Exception {
        mockMvc.perform(post("/api/titulares/1/exclusao").contentType("application/json").content("{\"confirmacao\": true}"))
                .andExpect(status().isCreated());
        mockMvc.perform(get("/api/titulares").param("busca", "Roberto Lucas"))
                .andExpect(jsonPath("$").isEmpty());

        mockMvc.perform(post("/api/roteiro/reiniciar"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.agora").value(org.hamcrest.Matchers.startsWith("2026-10-23T09:3")));

        mockMvc.perform(get("/api/titulares").param("busca", "Roberto Lucas"))
                .andExpect(jsonPath("$[0].id").value(1))
                .andExpect(jsonPath("$[0].nome").value("Roberto Lucas Almeida"));
        quadroDeAvisosSegueAOrdemDoRoteiro();
        robertoTemAExclusaoDoRoteiro();
    }
}
