import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from comum import NEUTRO, SERIE, carregar, leitura, mostrar, num, pct, rodape

ped, conv, post, cli, rec, loja = carregar()
st.title("Efeito Atria")
st.markdown("Comparar a loja antes e depois da Atria mistura o efeito da ferramenta com tendência e sazonalidade. Por isso a simulação tem "
            "**três lojas que adotam a Atria em datas diferentes** e **uma loja de controle que nunca adota**. A diferença em diferenças compara "
            "a mudança de cada loja com a mudança da loja de controle **nas mesmas semanas**.")

c = conv.dropna(subset=["tempo_primeira_resposta_min"]).merge(loja[["loja_id", "nome", "grupo", "data_adocao_atria"]], on="loja_id")
c["semana"] = c.iniciada_em.dt.to_period("W-SUN").dt.start_time
c["ate_1h"] = (c.tempo_primeira_resposta_min <= 60).astype(float)

metricas = {"Tempo até a 1ª resposta (mediana, min)": ("tempo_primeira_resposta_min", "median", False),
            "Conversas respondidas em até 1 h (%)": ("ate_1h", "mean", True)}
escolha = st.radio("Indicador", list(metricas), horizontal=True)
col, agg, eh_pct = metricas[escolha]
fator = 100 if eh_pct else 1

tratadas = loja[loja.grupo == "tratada"].sort_values("data_adocao_atria")
controle = loja[loja.grupo == "controle"].iloc[0]
nome = st.selectbox("Loja que adotou a Atria", tratadas.nome)
lj = tratadas[tratadas.nome == nome].iloc[0]
adocao = lj.data_adocao_atria

s = c[c.loja_id.isin([lj.loja_id, controle.loja_id])].groupby(["semana", "nome"])[col].agg(agg).unstack() * fator
s = s.rolling(4, min_periods=2).mean()
fig = go.Figure()
fig.add_scatter(x=s.index, y=s[controle.nome], name=f"{controle.nome} (controle, nunca adotou)", mode="lines", line=dict(color=NEUTRO, width=2),
                hovertemplate="%{x|%d/%m/%Y}: %{y:.1f}<extra>controle</extra>")
fig.add_scatter(x=s.index, y=s[nome], name=nome, mode="lines", line=dict(color=SERIE[1], width=2.5),
                hovertemplate="%{x|%d/%m/%Y}: %{y:.1f}<extra>" + nome + "</extra>")
fig.add_vrect(x0=adocao, x1=adocao + pd.Timedelta(weeks=8), fillcolor=SERIE[1], opacity=0.15, line_width=0,
              annotation_text="adaptação", annotation_position="bottom left")
fig.add_vline(x=adocao, line=dict(color="#fdfdfd", dash="dash", width=1.5))
fig.add_annotation(x=adocao, y=0.98, yref="paper", text=f" Início da Atria: {adocao:%d/%m/%Y}", showarrow=False, xanchor="left",
                   yanchor="top", font=dict(color="#fdfdfd"))
fig.update_layout(title=f"{escolha}, média móvel de 4 semanas", yaxis=dict(rangemode="tozero"), xaxis=dict(tickformat="%m/%Y", hoverformat="%d/%m/%Y"), hovermode="x unified",
                  legend=dict(orientation="h", yanchor="top", y=-0.12, xanchor="left", x=0))
mostrar(fig, 420)


def janela(loja_id, ini, fim):
    d = c[(c.loja_id == loja_id) & (c.iniciada_em >= ini) & (c.iniciada_em < fim)][col]
    return d.agg(agg) * fator


linhas = []
for _, t in tratadas.iterrows():
    a0, a1 = t.data_adocao_atria - pd.Timedelta(weeks=12), t.data_adocao_atria
    d0, d1 = t.data_adocao_atria + pd.Timedelta(weeks=8), t.data_adocao_atria + pd.Timedelta(weeks=20)
    ta, td = janela(t.loja_id, a0, a1), janela(t.loja_id, d0, d1)
    ca, cd = janela(controle.loja_id, a0, a1), janela(controle.loja_id, d0, d1)
    linhas.append(dict(Loja=t.nome, Adoção=f"{t.data_adocao_atria:%d/%m/%Y}", **{"Antes (loja)": ta, "Depois (loja)": td,
                       "Antes (controle)": ca, "Depois (controle)": cd, "Diferença em diferenças": (td - ta) - (cd - ca)}))
tab = pd.DataFrame(linhas)
st.subheader("Diferença em diferenças por loja")
st.caption("Antes = 12 semanas antes da adoção. Depois = da 8ª à 20ª semana após a adoção (depois do período de adaptação). "
           "O controle é medido nas mesmas semanas de cada loja.")
casas = 1
st.dataframe(tab.assign(**{k: tab[k].map(lambda v: num(v, casas)) for k in tab.columns[2:]}), hide_index=True, width="stretch")

fig = go.Figure(go.Bar(x=tab["Diferença em diferenças"], y=tab.Loja, orientation="h", marker_color=SERIE[1],
                       text=[num(v, 1) for v in tab["Diferença em diferenças"]], textposition="inside", insidetextanchor="start",
                       textfont=dict(color="#222222"),
                       hovertemplate="%{y}: %{text}<extra></extra>"))
fig.add_vline(x=0, line=dict(color=NEUTRO, width=1))
fig.update_layout(title="Efeito estimado (loja − controle)", xaxis=dict(title="minutos" if not eh_pct else "pontos percentuais"))
mostrar(fig, 260)

media = tab["Diferença em diferenças"].mean()
if eh_pct:
    leitura(f"Descontada a variação da loja de controle nas mesmas semanas, as lojas passaram a responder em até 1 hora, em média, "
            f"{num(media, 1)} pontos percentuais a mais das conversas depois da Atria.")
else:
    leitura(f"Descontada a variação da loja de controle nas mesmas semanas, a mediana do tempo até a primeira resposta caiu, em média, "
            f"{num(-media, 0)} minutos nas lojas que adotaram a Atria.")
st.caption("Limites: o controle é uma loja só e oscila com o acaso; e os dados são simulados, com o efeito plantado de propósito. "
           "O objetivo é mostrar o desenho que evita a armadilha do “antes e depois” simples.")
rodape()
