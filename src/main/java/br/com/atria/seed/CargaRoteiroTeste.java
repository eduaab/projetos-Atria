package br.com.atria.seed;

import br.com.atria.model.Acesso;
import br.com.atria.model.Alerta;
import br.com.atria.model.Conexao;
import br.com.atria.model.DadoIdentificado;
import br.com.atria.model.Evidencia;
import br.com.atria.model.IdentidadePlataforma;
import br.com.atria.model.Interacao;
import br.com.atria.model.Lojista;
import br.com.atria.model.PendenciaCanal;
import br.com.atria.model.Plataforma;
import br.com.atria.model.RegistroAuditoria;
import br.com.atria.model.SolicitacaoLgpd;
import br.com.atria.model.Titular;
import br.com.atria.model.Usuario;
import br.com.atria.model.enums.AcaoAuditoria;
import br.com.atria.model.enums.CanalOrigem;
import br.com.atria.model.enums.MetodoVinculo;
import br.com.atria.model.enums.PapelUsuario;
import br.com.atria.model.enums.StatusAlerta;
import br.com.atria.model.enums.StatusSolicitacao;
import br.com.atria.model.enums.TipoAlerta;
import br.com.atria.model.enums.TipoDado;
import br.com.atria.model.enums.TipoInteracao;
import br.com.atria.model.enums.TipoPendencia;
import br.com.atria.model.enums.TipoPlataforma;
import br.com.atria.model.enums.TipoSolicitacao;
import br.com.atria.repository.AcessoRepository;
import br.com.atria.repository.AlertaRepository;
import br.com.atria.repository.ConexaoRepository;
import br.com.atria.repository.DadoIdentificadoRepository;
import br.com.atria.repository.EvidenciaRepository;
import br.com.atria.repository.IdentidadePlataformaRepository;
import br.com.atria.repository.InteracaoRepository;
import br.com.atria.repository.LojistaRepository;
import br.com.atria.repository.PendenciaCanalRepository;
import br.com.atria.repository.PlataformaRepository;
import br.com.atria.repository.RegistroAuditoriaRepository;
import br.com.atria.repository.SolicitacaoLgpdRepository;
import br.com.atria.repository.TitularRepository;
import br.com.atria.repository.UsuarioRepository;
import br.com.atria.service.AlertaService;
import br.com.atria.service.FabricaAlertas;
import br.com.atria.service.regra.CalculadoraPrazo;
import br.com.atria.service.regra.GeradorHashComprovante;
import br.com.atria.service.regra.MascaradorCpf;
import br.com.atria.service.regra.NormalizadorTexto;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.Clock;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;

/**
 * Dados do "Roteiro de teste com usuários — Atria" (modo roteiro, perfil {@code roteiro}).
 *
 * <p>O relógio começa em 23/10/2026, 09:30 ({@code application-roteiro.properties}), então as datas abaixo são fixas
 * e cada sessão vê a mesma tela. Quadro de avisos esperado na Home, de cima para baixo:
 * <ol>
 *     <li>Prazo LGPD: Exclusão — Paulo Roberto Sales, via WhatsApp, venceu há 25 dias (alta)</li>
 *     <li>Acesso não revogado de ex-funcionário — Patrícia Lima no Mercado Livre, 30 clientes afetados (alta)</li>
 *     <li>Reclamação não atendida no WhatsApp — Larissa Gomes Teixeira (alta)</li>
 *     <li>Pedido não enviado na Nuvemshop — Priscila Andrade Moraes (média, em análise)</li>
 *     <li>Prazo LGPD: Portabilidade — Gabriela Nunes Pacheco, via e-mail, vence em 9 dias (baixa)</li>
 * </ol>
 * O pedido do Roberto chega depois da última varredura de alertas, então ainda não tem aviso: o participante precisa
 * encontrá-lo pela busca ou pela lista de Clientes. (O botão "Executar varredura" da Central de alertas cria o aviso.)
 * Tarefa 2: Roberto Lucas Almeida, solicitação ATR-4K8Q2M7T (Exclusão, Instagram, aberta em 12/10/2026, pendente),
 * dados no WhatsApp, Instagram, TikTok Shop e Nuvemshop.
 */
@Component
@Profile(CargaRoteiroTeste.PERFIL)
public class CargaRoteiroTeste implements CommandLineRunner {
    public static final String PERFIL = "roteiro";
    public static final String PROTOCOLO_ROBERTO = "ATR-4K8Q2M7T";

    private static final Logger LOG = LoggerFactory.getLogger(CargaRoteiroTeste.class);
    private static final List<String> CONECTADAS = List.of("whatsapp", "instagram", "nuvemshop", "mercado-livre");
    private static final Set<String> COMERCIAIS = Set.of("nuvemshop", "mercado-livre", "shopee", "shein", "tiktok-shop");

    /** 34 clientes; 30 deles compram no Mercado Livre (são os "30 clientes afetados" pelo acesso da ex-funcionária). */
    private static final List<TitularFicticio> TITULARES = List.of(
            TitularFicticio.de("Roberto Lucas Almeida", "whatsapp instagram tiktok-shop nuvemshop"),
            TitularFicticio.de("Paulo Roberto Sales", "whatsapp mercado-livre"),
            TitularFicticio.de("Ana Beatriz Souza", "instagram mercado-livre nuvemshop"),
            TitularFicticio.de("Larissa Gomes Teixeira", "whatsapp"),
            TitularFicticio.de("Priscila Andrade Moraes", "nuvemshop"),
            TitularFicticio.de("Gabriela Nunes Pacheco", "shein instagram"),
            TitularFicticio.de("Mariana Souza Lima", "instagram mercado-livre"),
            TitularFicticio.de("Carlos Henrique Melo", "whatsapp mercado-livre"),
            TitularFicticio.de("Fernanda Oliveira Castro", "nuvemshop whatsapp instagram mercado-livre"),
            TitularFicticio.de("Juliana Pereira Barros", "instagram mercado-livre"),
            TitularFicticio.de("Beatriz Cavalcanti Rocha", "mercado-livre shopee shein"),
            TitularFicticio.de("Renata Moura Farias", "nuvemshop mercado-livre"),
            TitularFicticio.de("Aline Ribeiro Duarte", "instagram whatsapp mercado-livre"),
            TitularFicticio.de("Vanessa Lopes Arruda", "mercado-livre"),
            TitularFicticio.de("Thiago Martins Siqueira", "whatsapp mercado-livre"),
            TitularFicticio.de("Luana Freitas Bezerra", "instagram mercado-livre"),
            TitularFicticio.de("Débora Campos Lins", "tiktok-shop mercado-livre"),
            TitularFicticio.de("Rafaela Costa Brandão", "whatsapp mercado-livre"),
            TitularFicticio.de("Isabela Vieira Montenegro", "shopee mercado-livre"),
            TitularFicticio.de("Natália Barbosa Queiroz", "mercado-livre nuvemshop"),
            TitularFicticio.de("Letícia Araújo Cordeiro", "instagram mercado-livre"),
            TitularFicticio.de("Helena Dias Carvalho", "whatsapp nuvemshop instagram mercado-livre shein"),
            TitularFicticio.de("Tatiane Correia Maciel", "nuvemshop mercado-livre"),
            TitularFicticio.de("Sabrina Melo Guimarães", "instagram mercado-livre"),
            TitularFicticio.de("Cláudia Ramos Pimentel", "whatsapp mercado-livre"),
            TitularFicticio.de("Marcos Vinícius Lima", "mercado-livre nuvemshop"),
            TitularFicticio.de("Eduarda Fonseca Leal", "instagram mercado-livre"),
            TitularFicticio.de("Camila Prado Nogueira", "mercado-livre shopee"),
            TitularFicticio.de("Bianca Torres Vasconcelos", "instagram mercado-livre"),
            TitularFicticio.de("Lívia Moreira Sampaio", "mercado-livre"),
            TitularFicticio.de("Joana Bastos Rezende", "whatsapp mercado-livre"),
            TitularFicticio.de("Daniela Freire Avelar", "mercado-livre nuvemshop"),
            TitularFicticio.de("Sílvia Antunes Coelho", "mercado-livre"),
            TitularFicticio.de("Viviane Rocha Medeiros", "instagram mercado-livre"));

    private final LojistaRepository lojistaRepository;
    private final PlataformaRepository plataformaRepository;
    private final ConexaoRepository conexaoRepository;
    private final UsuarioRepository usuarioRepository;
    private final AcessoRepository acessoRepository;
    private final TitularRepository titularRepository;
    private final IdentidadePlataformaRepository identidadeRepository;
    private final DadoIdentificadoRepository dadoRepository;
    private final InteracaoRepository interacaoRepository;
    private final SolicitacaoLgpdRepository solicitacaoRepository;
    private final EvidenciaRepository evidenciaRepository;
    private final PendenciaCanalRepository pendenciaRepository;
    private final AlertaRepository alertaRepository;
    private final RegistroAuditoriaRepository auditoriaRepository;
    private final AlertaService alertaService;
    private final FabricaAlertas fabricaAlertas;
    private final CalculadoraPrazo calculadoraPrazo;
    private final GeradorHashComprovante geradorHash;
    private final Clock clock;

    private Random aleatorio;
    private int protocolos;

    public CargaRoteiroTeste(LojistaRepository lojistaRepository, PlataformaRepository plataformaRepository,
                             ConexaoRepository conexaoRepository, UsuarioRepository usuarioRepository,
                             AcessoRepository acessoRepository, TitularRepository titularRepository,
                             IdentidadePlataformaRepository identidadeRepository, DadoIdentificadoRepository dadoRepository,
                             InteracaoRepository interacaoRepository, SolicitacaoLgpdRepository solicitacaoRepository,
                             EvidenciaRepository evidenciaRepository, PendenciaCanalRepository pendenciaRepository,
                             AlertaRepository alertaRepository, RegistroAuditoriaRepository auditoriaRepository,
                             AlertaService alertaService, FabricaAlertas fabricaAlertas, CalculadoraPrazo calculadoraPrazo,
                             GeradorHashComprovante geradorHash, Clock clock) {
        this.lojistaRepository = lojistaRepository;
        this.plataformaRepository = plataformaRepository;
        this.conexaoRepository = conexaoRepository;
        this.usuarioRepository = usuarioRepository;
        this.acessoRepository = acessoRepository;
        this.titularRepository = titularRepository;
        this.identidadeRepository = identidadeRepository;
        this.dadoRepository = dadoRepository;
        this.interacaoRepository = interacaoRepository;
        this.solicitacaoRepository = solicitacaoRepository;
        this.evidenciaRepository = evidenciaRepository;
        this.pendenciaRepository = pendenciaRepository;
        this.alertaRepository = alertaRepository;
        this.auditoriaRepository = auditoriaRepository;
        this.alertaService = alertaService;
        this.fabricaAlertas = fabricaAlertas;
        this.calculadoraPrazo = calculadoraPrazo;
        this.geradorHash = geradorHash;
        this.clock = clock;
    }

    @Override
    public void run(String... args) {
        if (lojistaRepository.count() > 0) return;
        aleatorio = new Random(2026); // mesma semente a cada carga: o reinício devolve exatamente os mesmos dados
        protocolos = 0;
        LocalDateTime agora = LocalDateTime.now(clock);

        Lojista lojista = lojistaRepository.save(new Lojista("Flor de Lis Moda", "flor-de-lis-moda", "Moda feminina",
                "PE", "Recife", agora.toLocalDate().minusMonths(8)));
        Map<String, Plataforma> plataformas = criarPlataformas();
        Map<String, Conexao> conexoes = criarConexoes(lojista, plataformas, agora);
        criarUsuariosEAcessos(lojista, conexoes, agora);
        List<Titular> titulares = criarTitulares(lojista, plataformas, agora);
        criarInteracoes(titulares, plataformas, agora);
        criarSolicitacoes(titulares, plataformas);
        criarPendencias(lojista, titulares, plataformas);
        criarHistoricoDeAlertas(lojista, titulares, plataformas);
        criarAuditoriaAntiga(lojista, conexoes, plataformas, agora);

        alertaService.executarVarredura();
        marcarPedidoDaPriscilaEmAnalise();
        abrirPedidoDoRoberto(titulares.get(0), plataformas);
        LOG.info("Modo roteiro: dados do teste com usuários carregados ({} titulares, {} alertas, hoje = {}).",
                titularRepository.count(), alertaRepository.count(), agora.toLocalDate());
    }

    private Map<String, Plataforma> criarPlataformas() {
        Map<String, Plataforma> plataformas = new LinkedHashMap<>();
        List.of(
                new Plataforma("whatsapp", "WhatsApp", TipoPlataforma.MENSAGERIA,
                        List.of("Ler mensagens recebidas", "Ver contatos dos clientes", "Ver status de atendimento")),
                new Plataforma("instagram", "Instagram", TipoPlataforma.REDE_SOCIAL,
                        List.of("Ler mensagens diretas", "Ler comentários das publicações", "Ver perfil de quem compra")),
                new Plataforma("nuvemshop", "Nuvemshop", TipoPlataforma.LOJA_PROPRIA,
                        List.of("Ler pedidos", "Ler cadastro de clientes", "Ler carrinhos abandonados")),
                new Plataforma("mercado-livre", "Mercado Livre", TipoPlataforma.MARKETPLACE,
                        List.of("Ler pedidos", "Ler perguntas e reclamações", "Ver dados de envio")),
                new Plataforma("shopee", "Shopee", TipoPlataforma.MARKETPLACE,
                        List.of("Ler pedidos", "Ler conversas com compradores", "Ver dados de envio")),
                new Plataforma("shein", "Shein", TipoPlataforma.MARKETPLACE,
                        List.of("Ler pedidos", "Ver avaliações de clientes")),
                new Plataforma("tiktok-shop", "TikTok Shop", TipoPlataforma.MARKETPLACE,
                        List.of("Ler pedidos", "Ler mensagens de compradores", "Ver dados de envio"))
        ).forEach(p -> plataformas.put(p.getSlug(), plataformaRepository.save(p)));
        return plataformas;
    }

    private Map<String, Conexao> criarConexoes(Lojista lojista, Map<String, Plataforma> plataformas, LocalDateTime agora) {
        Map<String, Conexao> conexoes = new LinkedHashMap<>();
        int diasAtras = 230;
        for (String slug : CONECTADAS) {
            Conexao conexao = new Conexao(lojista.getId(), plataformas.get(slug).getId());
            conexao.conectar(agora.minusDays(diasAtras).withHour(10));
            conexao.sincronizar(agora.minusMinutes(5 + diasAtras % 40));
            conexoes.put(slug, conexaoRepository.save(conexao));
            diasAtras -= 45;
        }
        return conexoes;
    }

    /** Patrícia Lima saiu em 06/10/2026: o acesso ao Instagram foi revogado, o do Mercado Livre ficou ativo. */
    private void criarUsuariosEAcessos(Lojista lojista, Map<String, Conexao> conexoes, LocalDateTime agora) {
        LocalDateTime inicio = agora.minusMonths(8);
        LocalDateTime desligamento = data(2026, 10, 6, 18, 0);
        Usuario dona = salvarUsuario(lojista, "Juliana Ferraz", "juliana@flordelis.exemplo.com", PapelUsuario.DONO, inicio, null);
        Usuario atendente = salvarUsuario(lojista, "Camila Rocha", "camila@flordelis.exemplo.com", PapelUsuario.ATENDENTE, inicio.plusMonths(1), null);
        Usuario estoquista = salvarUsuario(lojista, "Diego Santos", "diego@flordelis.exemplo.com", PapelUsuario.ESTOQUISTA, inicio.plusMonths(2), null);
        Usuario desligada = salvarUsuario(lojista, "Patrícia Lima", "patricia@flordelis.exemplo.com", PapelUsuario.ATENDENTE,
                inicio.plusMonths(1), desligamento);

        conexoes.values().forEach(c -> conceder(dona, c, c.getConectadaEm()));
        conceder(atendente, conexoes.get("whatsapp"), agora.minusMonths(7));
        conceder(atendente, conexoes.get("instagram"), agora.minusMonths(7));
        conceder(estoquista, conexoes.get("nuvemshop"), agora.minusMonths(6));
        conceder(desligada, conexoes.get("mercado-livre"), agora.minusMonths(7));
        Acesso revogado = conceder(desligada, conexoes.get("instagram"), agora.minusMonths(7));
        revogado.revogar(desligamento);
        acessoRepository.save(revogado);
    }

    private Usuario salvarUsuario(Lojista lojista, String nome, String email, PapelUsuario papel,
                                  LocalDateTime admissao, LocalDateTime desligamento) {
        return usuarioRepository.save(new Usuario(lojista.getId(), nome, email, papel, admissao.toLocalDate(),
                desligamento == null ? null : desligamento.toLocalDate()));
    }

    private Acesso conceder(Usuario usuario, Conexao conexao, LocalDateTime quando) {
        return acessoRepository.save(new Acesso(usuario.getId(), conexao.getId(), quando));
    }

    private List<Titular> criarTitulares(Lojista lojista, Map<String, Plataforma> plataformas, LocalDateTime agora) {
        List<Titular> titulares = new ArrayList<>();
        for (int i = 0; i < TITULARES.size(); i++) {
            TitularFicticio molde = TITULARES.get(i);
            Titular titular = titularRepository.save(new Titular(lojista.getId(), molde.nome(),
                    CpfFicticio.aPartirDe(123_456_789L + i * 7_919_731L), emailDe(molde.nome()), telefoneDe(i),
                    String.format("5%04d-%03d", (1000 + i * 311) % 10000, (i * 97) % 1000),
                    agora.minusDays(60 + aleatorio.nextInt(380))));
            titulares.add(titular);
            molde.plataformas().forEach(slug -> identificar(titular, plataformas.get(slug), agora));
        }
        return titulares;
    }

    private void identificar(Titular titular, Plataforma plataforma, LocalDateTime agora) {
        LocalDateTime quando = agora.minusDays(20 + aleatorio.nextInt(200));
        String primeiroNome = NormalizadorTexto.normalizar(titular.getNome().split(" ")[0]);
        String sobrenome = NormalizadorTexto.normalizar(titular.getNome().substring(titular.getNome().lastIndexOf(' ') + 1));
        switch (plataforma.getSlug()) {
            case "whatsapp" -> {
                vincular(titular, plataforma, titular.getTelefone(), MetodoVinculo.TELEFONE, quando, TipoDado.NOME, TipoDado.TELEFONE);
                if (titular.getId() % 6 == 1) registrarDado(titular, plataforma, TipoDado.CPF, quando);
            }
            case "instagram" -> vincular(titular, plataforma, "@" + primeiroNome + "." + sobrenome, MetodoVinculo.MANUAL, quando, TipoDado.NOME);
            case "nuvemshop" -> vincular(titular, plataforma, titular.getEmail(), MetodoVinculo.EMAIL, quando,
                    TipoDado.NOME, TipoDado.CPF, TipoDado.EMAIL, TipoDado.TELEFONE, TipoDado.ENDERECO);
            case "mercado-livre" -> vincular(titular, plataforma, "ML-" + (40_000_000 + titular.getId() * 7_331), MetodoVinculo.CPF, quando,
                    TipoDado.NOME, TipoDado.CPF, TipoDado.TELEFONE, TipoDado.ENDERECO);
            case "shopee" -> vincular(titular, plataforma, "SHP-" + (8_100_000 + titular.getId() * 913), MetodoVinculo.CPF, quando,
                    TipoDado.NOME, TipoDado.CPF, TipoDado.ENDERECO);
            case "shein" -> vincular(titular, plataforma, titular.getEmail(), MetodoVinculo.EMAIL, quando,
                    TipoDado.NOME, TipoDado.EMAIL, TipoDado.ENDERECO);
            default -> vincular(titular, plataforma, "@" + primeiroNome + "_" + sobrenome, MetodoVinculo.MANUAL, quando, TipoDado.NOME);
        }
    }

    private void vincular(Titular titular, Plataforma plataforma, String idExterno, MetodoVinculo metodo,
                          LocalDateTime quando, TipoDado... tipos) {
        identidadeRepository.save(new IdentidadePlataforma(titular.getId(), plataforma.getId(), idExterno, metodo, quando));
        for (TipoDado tipo : tipos) {
            registrarDado(titular, plataforma, tipo, quando);
        }
    }

    private void registrarDado(Titular titular, Plataforma plataforma, TipoDado tipo, LocalDateTime quando) {
        dadoRepository.save(new DadoIdentificado(titular.getId(), plataforma.getId(), tipo, quando));
    }

    private void criarInteracoes(List<Titular> titulares, Map<String, Plataforma> plataformas, LocalDateTime agora) {
        for (int i = 0; i < titulares.size(); i++) {
            Titular titular = titulares.get(i);
            List<String> slugs = TITULARES.get(i).plataformas();
            List<String> lojas = slugs.stream().filter(COMERCIAIS::contains).toList();
            List<String> canaisDeVenda = lojas.isEmpty() ? slugs : lojas;

            int compras = 1 + aleatorio.nextInt(5);
            for (int c = 0; c < compras; c++) {
                BigDecimal valor = BigDecimal.valueOf(59.90 + aleatorio.nextInt(40) * 10).setScale(2, RoundingMode.HALF_UP);
                interagir(titular, plataformas.get(sortear(canaisDeVenda)), TipoInteracao.COMPRA_FINALIZADA, agora.minusDays(14 + aleatorio.nextInt(300)), valor);
            }
            slugs.stream().filter(s -> s.equals("whatsapp") || s.equals("instagram")).forEach(s ->
                    interagir(titular, plataformas.get(s), TipoInteracao.MENSAGEM, agora.minusDays(15 + aleatorio.nextInt(120)), null));
        }
    }

    private void criarSolicitacoes(List<Titular> titulares, Map<String, Plataforma> plataformas) {
        abrirSolicitacao(titulares.get(1), TipoSolicitacao.EXCLUSAO, CanalOrigem.WHATSAPP, plataformas.get("whatsapp"),
                data(2026, 9, 13, 16, 40), StatusSolicitacao.PENDENTE, null);
        abrirSolicitacao(titulares.get(5), TipoSolicitacao.PORTABILIDADE, CanalOrigem.EMAIL, null,
                data(2026, 10, 17, 11, 5), StatusSolicitacao.PENDENTE, null);

        Titular mariana = titulares.get(6);
        SolicitacaoLgpd acesso = abrirSolicitacao(mariana, TipoSolicitacao.ACESSO, CanalOrigem.INSTAGRAM, plataformas.get("instagram"),
                data(2026, 8, 20, 9, 30), StatusSolicitacao.PENDENTE, null);
        concluirComEvidencia(acesso, MascaradorCpf.mascarar(mariana.getCpf()), List.of("Instagram", "Mercado Livre"), data(2026, 8, 28, 15, 0));
    }

    private void abrirPedidoDoRoberto(Titular roberto, Map<String, Plataforma> plataformas) {
        abrirSolicitacao(roberto, TipoSolicitacao.EXCLUSAO, CanalOrigem.INSTAGRAM, plataformas.get("instagram"),
                data(2026, 10, 12, 10, 14), StatusSolicitacao.PENDENTE, PROTOCOLO_ROBERTO);
    }

    private SolicitacaoLgpd abrirSolicitacao(Titular titular, TipoSolicitacao tipo, CanalOrigem canal, Plataforma plataformaDoCanal,
                                             LocalDateTime abertaEm, StatusSolicitacao status, String protocolo) {
        SolicitacaoLgpd solicitacao = new SolicitacaoLgpd(titular.getId(), tipo, canal, abertaEm,
                calculadoraPrazo.calcularPrazo(abertaEm), protocolo != null ? protocolo : proximoProtocolo());
        solicitacao.alterarStatus(status);
        interagir(titular, plataformaDoCanal, TipoInteracao.SOLICITACAO_LGPD, abertaEm, null);
        return solicitacaoRepository.save(solicitacao);
    }

    /** Protocolos fixos, para a ficha de observação não mudar entre uma sessão e outra. */
    private String proximoProtocolo() {
        return List.of("ATR-7C2D91B4", "ATR-3E8F05A2", "ATR-B61A4D09").get(protocolos++);
    }

    private void concluirComEvidencia(SolicitacaoLgpd solicitacao, String cpfMascarado, List<String> plataformas, LocalDateTime quando) {
        solicitacao.concluir(quando);
        solicitacaoRepository.save(solicitacao);
        String hash = geradorHash.gerar(solicitacao.getProtocolo(), solicitacao.getTipo().name(), cpfMascarado,
                String.join(",", plataformas), quando.toString());
        evidenciaRepository.save(new Evidencia(solicitacao.getId(), quando, cpfMascarado, plataformas, hash, solicitacao.getProtocolo()));
    }

    /** Só as duas pendências do roteiro ficam abertas: a reclamação da Larissa e o pedido da Priscila. */
    private void criarPendencias(Lojista lojista, List<Titular> titulares, Map<String, Plataforma> plataformas) {
        pendencia(lojista, titulares.get(3), plataformas.get("whatsapp"), TipoPendencia.RECLAMACAO_PENDENTE, data(2026, 10, 21, 14, 20));
        pendencia(lojista, titulares.get(4), plataformas.get("nuvemshop"), TipoPendencia.PEDIDO_NAO_ENVIADO, data(2026, 10, 20, 16, 5));
    }

    private void marcarPedidoDaPriscilaEmAnalise() {
        alertaRepository.findAll().stream()
                .filter(a -> a.isAberto() && a.getTipo() == TipoAlerta.PEDIDO_NAO_ENVIADO)
                .forEach(a -> {
                    a.alterarStatus(StatusAlerta.EM_ANALISE, LocalDateTime.now(clock));
                    alertaRepository.save(a);
                });
    }

    private PendenciaCanal pendencia(Lojista lojista, Titular titular, Plataforma plataforma, TipoPendencia tipo, LocalDateTime desde) {
        if (tipo == TipoPendencia.RECLAMACAO_PENDENTE) {
            interagir(titular, plataforma, TipoInteracao.RECLAMACAO, desde, null);
        }
        return pendenciaRepository.save(new PendenciaCanal(lojista.getId(), plataforma.getId(), titular.getId(), tipo, desde));
    }

    /** Ocorrências antigas já resolvidas, para o histórico da tela Riscos não ficar vazio. */
    private void criarHistoricoDeAlertas(Lojista lojista, List<Titular> titulares, Map<String, Plataforma> plataformas) {
        historico(lojista, titulares.get(8), plataformas.get("whatsapp"), TipoPendencia.MENSAGEM_SEM_RESPOSTA, data(2026, 9, 10, 10, 0), 3);
        historico(lojista, titulares.get(10), plataformas.get("mercado-livre"), TipoPendencia.RECLAMACAO_PENDENTE, data(2026, 9, 18, 15, 30), 30);
        historico(lojista, titulares.get(15), plataformas.get("instagram"), TipoPendencia.MENSAGEM_SEM_RESPOSTA, data(2026, 9, 29, 19, 10), 2);
        historico(lojista, titulares.get(21), plataformas.get("nuvemshop"), TipoPendencia.PEDIDO_NAO_ENVIADO, data(2026, 10, 6, 9, 0), 26);
        historico(lojista, titulares.get(12), plataformas.get("whatsapp"), TipoPendencia.MENSAGEM_SEM_RESPOSTA, data(2026, 10, 15, 11, 45), 5);
    }

    private void historico(Lojista lojista, Titular titular, Plataforma plataforma, TipoPendencia tipo,
                           LocalDateTime desde, int horasAteResolver) {
        PendenciaCanal pendencia = pendencia(lojista, titular, plataforma, tipo, desde);
        LocalDateTime resolvidoEm = desde.plusHours(horasAteResolver);
        Alerta alerta = fabricaAlertas.dePendencia(pendencia, plataforma, titular, resolvidoEm);
        alerta.resolver(resolvidoEm);
        alertaRepository.save(alerta);
        pendencia.resolver();
        pendenciaRepository.save(pendencia);
    }

    private void criarAuditoriaAntiga(Lojista lojista, Map<String, Conexao> conexoes,
                                      Map<String, Plataforma> plataformas, LocalDateTime agora) {
        conexoes.forEach((slug, conexao) -> auditar(lojista, AcaoAuditoria.CONEXAO_CRIADA,
                "Conexão com " + plataformas.get(slug).getNome() + " autorizada.", "Conexao", conexao.getId(), conexao.getConectadaEm()));
        auditar(lojista, AcaoAuditoria.ACESSO_REVOGADO, "Acesso de Patrícia Lima ao Instagram revogado.", "Acesso", null,
                data(2026, 10, 6, 18, 0));
        solicitacaoRepository.findAll().stream().filter(s -> !s.isAberta()).forEach(s -> auditar(lojista,
                AcaoAuditoria.SOLICITACAO_CONCLUIDA, "Solicitação " + s.getProtocolo() + " (" + s.getTipo().getDescricao()
                        + ") concluída com comprovante.", "SolicitacaoLgpd", s.getId(), s.getConcluidaEm()));
        alertaRepository.findAll().forEach(a -> auditar(lojista, AcaoAuditoria.ALERTA_STATUS_ALTERADO,
                "Alerta #" + a.getId() + " (" + a.getTipo().getDescricao() + ") passou de Aberto para Resolvido.", "Alerta", a.getId(), a.getResolvidoEm()));
    }

    private void auditar(Lojista lojista, AcaoAuditoria acao, String descricao, String entidade, Long entidadeId, LocalDateTime quando) {
        auditoriaRepository.save(new RegistroAuditoria(lojista.getId(), acao, descricao, entidade, entidadeId, quando));
    }

    private void interagir(Titular titular, Plataforma plataforma, TipoInteracao tipo, LocalDateTime data, BigDecimal valor) {
        interacaoRepository.save(new Interacao(titular.getId(), plataforma == null ? null : plataforma.getId(), tipo, data, valor));
    }

    private String sortear(List<String> opcoes) {
        return opcoes.get(aleatorio.nextInt(opcoes.size()));
    }

    private static LocalDateTime data(int ano, int mes, int dia, int hora, int minuto) {
        return LocalDateTime.of(ano, mes, dia, hora, minuto);
    }

    private static String emailDe(String nome) {
        String[] partes = NormalizadorTexto.normalizar(nome).replace(".", "").split(" ");
        return partes[0] + "." + partes[partes.length - 1] + "@exemplo.com";
    }

    private static String telefoneDe(int indice) {
        return String.format("(81) 9%04d-%04d", 8100 + (indice * 37) % 1900, (1234 + indice * 4567) % 10000);
    }
}
