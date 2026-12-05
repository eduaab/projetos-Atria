package br.com.atria;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

/** Integridade dos dados fictícios e dos relacionamentos entre clientes, solicitações e alertas, pela API. */
@SpringBootTest
@AutoConfigureMockMvc
class DadosFicticiosIntegridadeTest {
    @Autowired
    MockMvc mockMvc;
    @Autowired
    ObjectMapper json;

    private JsonNode consultar(String caminho) throws Exception {
        return json.readTree(mockMvc.perform(get(caminho)).andReturn().getResponse().getContentAsString());
    }

    @Test
    void clientesTemCpfValidoEUnicoESoPlataformasExistentes() throws Exception {
        Set<String> plataformas = new HashSet<>();
        consultar("/api/plataformas").forEach(p -> plataformas.add(p.get("slug").asText()));
        Set<String> cpfs = new HashSet<>();
        for (JsonNode resumo : consultar("/api/titulares")) {
            JsonNode cliente = consultar("/api/titulares/" + resumo.get("id").asLong());
            String cpf = cliente.get("cpf").asText();
            assertThat(cpfValido(cpf)).as("CPF de %s", cliente.get("nome").asText()).isTrue();
            assertThat(cpfs.add(cpf)).as("CPF repetido: %s", cpf).isTrue();
            cliente.get("plataformas").forEach(p -> assertThat(plataformas).contains(p.get("slug").asText()));
        }
    }

    @Test
    void solicitacoesApontamParaClientesEPrazoDe15Dias() throws Exception {
        for (JsonNode s : consultar("/api/solicitacoes")) {
            JsonNode cliente = consultar("/api/titulares/" + s.get("titularId").asLong());
            assertThat(cliente.has("id")).as("cliente da solicitação %s", s.get("protocolo").asText()).isTrue();
            boolean noPerfil = false;
            for (JsonNode daCliente : cliente.get("solicitacoes")) noPerfil |= daCliente.get("id").asLong() == s.get("id").asLong();
            assertThat(noPerfil).as("solicitação %s no perfil do cliente", s.get("protocolo").asText()).isTrue();

            LocalDateTime aberta = LocalDateTime.parse(s.get("abertaEm").asText());
            assertThat(ChronoUnit.DAYS.between(aberta.toLocalDate(), LocalDate.parse(s.get("prazo").asText()))).isEqualTo(15);
            if (!s.get("concluidaEm").isNull()) {
                assertThat(LocalDateTime.parse(s.get("concluidaEm").asText())).isAfterOrEqualTo(aberta);
            }
        }
    }

    @Test
    void alertasApontamParaSolicitacaoClienteEPlataformaExistentes() throws Exception {
        Map<Long, Long> clienteDaSolicitacao = new HashMap<>();
        Set<Long> abertasComAlerta = new HashSet<>();
        Set<Long> abertas = new HashSet<>();
        for (JsonNode s : consultar("/api/solicitacoes")) {
            clienteDaSolicitacao.put(s.get("id").asLong(), s.get("titularId").asLong());
            if (!"CONCLUIDA".equals(s.get("status").asText())) abertas.add(s.get("id").asLong());
        }
        Set<String> plataformas = new HashSet<>();
        consultar("/api/plataformas").forEach(p -> plataformas.add(p.get("slug").asText()));

        for (JsonNode a : consultar("/api/alertas")) {
            if ("SOLICITACAO".equals(a.get("tipoOrigem").asText())) {
                long origem = a.get("origemId").asLong();
                assertThat(clienteDaSolicitacao).containsKey(origem);
                assertThat(a.get("titularId").asLong()).isEqualTo(clienteDaSolicitacao.get(origem));
                if (!"RESOLVIDO".equals(a.get("status").asText())) abertasComAlerta.add(origem);
            }
            if (!a.get("plataformaSlug").isNull()) assertThat(plataformas).contains(a.get("plataformaSlug").asText());
            if (!a.get("titularId").isNull()) {
                assertThat(consultar("/api/titulares/" + a.get("titularId").asLong()).has("id")).isTrue();
            }
            assertThat("RESOLVIDO".equals(a.get("status").asText())).isEqualTo(!a.get("resolvidoEm").isNull());
        }
        assertThat(abertasComAlerta).as("toda solicitação aberta tem alerta de prazo").containsAll(abertas);
    }

    @Test
    void contadoresDaHomeBatemComAsListas() throws Exception {
        JsonNode c = consultar("/api/dashboard").get("contadores");
        int abertas = 0;
        for (JsonNode s : consultar("/api/solicitacoes")) if (!"CONCLUIDA".equals(s.get("status").asText())) abertas++;
        int alertasAbertos = 0;
        int alta = 0;
        for (JsonNode a : consultar("/api/alertas")) {
            if (!"RESOLVIDO".equals(a.get("status").asText())) {
                alertasAbertos++;
                if ("ALTA".equals(a.get("prioridade").asText())) alta++;
            }
        }
        assertThat(c.get("titulares").asInt()).isEqualTo(consultar("/api/titulares").size());
        assertThat(c.get("solicitacoesAbertas").asInt()).isEqualTo(abertas);
        assertThat(c.get("alertasAbertos").asInt()).isEqualTo(alertasAbertos);
        assertThat(c.get("alertasAltaPrioridade").asInt()).isEqualTo(alta);
    }

    private static boolean cpfValido(String cpf) {
        String d = cpf.replaceAll("\\D", "");
        if (d.length() != 11 || d.chars().distinct().count() == 1) return false;
        for (int n = 9; n <= 10; n++) {
            int soma = 0;
            for (int i = 0; i < n; i++) soma += (d.charAt(i) - '0') * (n + 1 - i);
            if ((soma * 10) % 11 % 10 != d.charAt(n) - '0') return false;
        }
        return true;
    }
}
