import streamlit as st

from comum import carregar, moeda_curta, num, pct, rodape

ped, conv, post, cli, rec, loja = carregar()
v = ped[ped.status != "CANCELADO"]

st.title("Atria · Análise e Visualização de Dados")
st.markdown(
    "A **Atria** reúne numa tela só as pendências de todas as plataformas de uma loja de moda. "
    "Este app mostra a parte analítica do projeto: de onde vêm os dados, como foram limpos, o que a exploração encontrou "
    "e como os modelos foram avaliados. A tela **Painel** do próprio app da Atria usa estes mesmos dados para falar com o lojista; "
    "aqui falamos com quem quer ver o método."
)

c = st.columns(5)
c[0].metric("Pedidos", num(len(ped)))
c[1].metric("Receita", moeda_curta(v.valor_itens.sum()))
c[2].metric("Margem líquida", pct(100 * v.lucro_liquido.sum() / v.valor_itens.sum()))
c[3].metric("Conversas", num(len(conv)))
c[4].metric("Clientes", num(len(cli)))

st.subheader("O que o lojista quer saber")
st.markdown("""
| Pergunta | Onde a resposta está |
|---|---|
| Onde ganho e onde perco dinheiro? | Análise exploratória → canais |
| As vendas têm tendência e sazonalidade? | Análise exploratória → tempo |
| Responder rápido vende mais? Quanto? | Análise exploratória → atendimento; Regressão → logística |
| Que post gera conversa de venda? | Análise exploratória → posts; Regressão → linear |
| Quem são meus clientes? | Segmentos de clientes |
| Dá para saber qual conversa vai virar pedido? E qual pedido vai virar reclamação? | Classificadores |
| A Atria melhorou a loja, descontando sazonalidade? | Efeito Atria |
""")

st.subheader("Como os dados chegam aqui")
st.markdown("""
1. **Simulação** com efeitos plantados e ruído (`gen_world.py`), porque a Atria ainda não tem lojistas reais e não poderia usar dados de clientes sem consentimento.
2. **Exportações “sujas”**, como cada plataforma exporta de verdade (`export_raw.py`).
3. **Limpeza** com registro de cada passo (`prep.py`) → veja *Preparação dos dados*.
4. **Modelo estrela** (`gen_tables.py`), do qual este app lê uma versão compacta (`export_streamlit.py`).
5. **Análises** nos notebooks (`analise/notebooks`) e aqui, de forma interativa.
""")
st.markdown("Use os **filtros da barra lateral** (loja e período) nas páginas de análise exploratória, segmentos e regressão.")
rodape()
