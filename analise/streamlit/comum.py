"""Dados, cores e formatação compartilhados pelas páginas do app."""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

PASTA = Path(__file__).resolve().parent
DADOS = PASTA / "dados"
DOCS = PASTA.parent / "docs"

# Cores da identidade da Atria (tema escuro), validadas para daltonismo sobre o fundo #222222.
# A ordem é fixa: a cor segue a entidade, nunca a posição no gráfico.
SERIE = ["#8fa555", "#a380cb", "#e76624", "#338ced", "#e24d8b"]
NEUTRO = "#9c9c9c"
TEXTO, TEXTO_2, GRADE = "#fdfdfd", "#c8c8c8", "#434343"
CANAIS = ["Nuvemshop", "Mercado Livre", "Shopee", "TikTok Shop", "Shein"]
COR_CANAL = dict(zip(CANAIS, SERIE))

pio.templates["atria"] = go.layout.Template(layout=dict(
    font=dict(family="Inter, sans-serif", color=TEXTO_2, size=13),
    title=dict(font=dict(color=TEXTO, size=16), x=0, xanchor="left", xref="paper", y=0.98, yanchor="top", yref="container"),
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    colorway=SERIE,
    xaxis=dict(gridcolor=GRADE, linecolor=GRADE, zeroline=False, ticks="", automargin=True, title=dict(standoff=12)),
    yaxis=dict(gridcolor=GRADE, linecolor=GRADE, zeroline=False, ticks="", automargin=True, title=dict(standoff=12)),
    legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0, title_text=""),
    hoverlabel=dict(bgcolor="#343434", bordercolor=GRADE, font=dict(color=TEXTO)),
    margin=dict(l=20, r=20, t=90, b=20),
    separators=",.",
))
pio.templates.default = "atria"


def moeda(v):
    return "R$ " + f"{v:,.0f}".replace(",", ".")


def moeda_curta(v):
    if abs(v) >= 1e6:
        return "R$ " + num(v / 1e6, 2) + " mi"
    if abs(v) >= 1e3:
        return "R$ " + num(v / 1e3, 0) + " mil"
    return moeda(v)


def pct(v, casas=1):
    return f"{v:.{casas}f}%".replace(".", ",")


def num(v, casas=0):
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mostrar(fig, altura=380):
    fig.update_layout(height=altura, separators=",.")
    st.plotly_chart(fig, width="stretch", theme=None, config={"displaylogo": False})


def leitura(texto):
    st.info(texto, icon=":material/lightbulb:")


@st.cache_data
def carregar():
    ped = pd.read_csv(DADOS / "pedidos.csv.gz", parse_dates=["data_pedido", "data_envio"])
    conv = pd.read_csv(DADOS / "conversas.csv.gz", parse_dates=["iniciada_em"])
    post = pd.read_csv(DADOS / "posts.csv.gz", parse_dates=["publicado_em"])
    cli = pd.read_csv(DADOS / "clientes.csv.gz")
    rec = pd.read_csv(DADOS / "reclamacoes.csv.gz")
    loja = pd.read_csv(DADOS / "lojas.csv.gz", parse_dates=["data_adocao_atria"])
    ped["mes"] = ped.data_pedido.dt.to_period("M").dt.to_timestamp()
    post["salv_comp"] = post.salvamentos + post.compartilhamentos
    return ped, conv, post, cli, rec, loja


def filtros():
    """Filtros da barra lateral: loja e período. Valem para as páginas exploratórias."""
    ped, conv, post, cli, rec, loja = carregar()
    nomes = {"Todas as lojas": None} | dict(zip(loja.nome, loja.loja_id))
    with st.sidebar:
        st.markdown("**Filtros**")
        escolha = st.selectbox("Loja", list(nomes), key="f_loja")
        ini, fim = ped.data_pedido.min().date(), ped.data_pedido.max().date()
        periodo = st.date_input("Período", (ini, fim), min_value=ini, max_value=fim, format="DD/MM/YYYY", key="f_periodo")
    lid = nomes[escolha]
    a, b = (periodo if isinstance(periodo, tuple) and len(periodo) == 2 else (ini, fim))
    a, b = pd.Timestamp(a), pd.Timestamp(b) + pd.Timedelta(days=1)

    def corta(df, col):
        m = (df[col] >= a) & (df[col] < b)
        if lid is not None:
            m &= df.loja_id == lid
        return df[m]

    return dict(ped=corta(ped, "data_pedido"), conv=corta(conv, "iniciada_em"), post=corta(post, "publicado_em"),
                cli=cli if lid is None else cli[cli.loja_id == lid], rec=rec, loja=loja, nome_loja=escolha)


def rodape():
    st.caption("Dados simulados (4 lojas de moda, 7 plataformas, dez/2024 a nov/2026), gerados com semente fixa pelos scripts "
               "de `analise/gen`. Taxas e fretes são hipóteses de simulação.")
