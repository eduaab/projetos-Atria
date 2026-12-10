import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from comum import COR_CANAL, NEUTRO, SERIE, filtros, leitura, moeda, mostrar, num, pct, rodape

f = filtros()
ped, conv, post = f["ped"], f["conv"], f["post"]
v = ped[ped.status != "CANCELADO"]

st.title("Análise exploratória")
st.caption(f"{f['nome_loja']} · {num(len(ped))} pedidos, {num(len(conv))} conversas e {num(len(post))} posts no período escolhido.")
if v.empty:
    st.warning("Não há pedidos com esses filtros.")
    st.stop()

abas = st.tabs(["Canais", "Tempo", "Distribuição", "Atendimento", "Posts"])

with abas[0]:
    g = v.groupby("canal").agg(pedidos=("pedido_id", "size"), receita=("valor_itens", "sum"), lucro=("lucro_liquido", "sum"),
                               ticket=("valor_itens", "median"))
    g["margem"] = 100 * g.lucro / g.receita
    c1, c2 = st.columns(2)
    r = g.sort_values("receita")
    fig = go.Figure(go.Bar(x=r.receita, y=r.index, orientation="h", marker_color=[COR_CANAL[i] for i in r.index],
                           text=[moeda(x) for x in r.receita], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: %{text}<extra></extra>"))
    fig.update_layout(title="Receita por canal", xaxis=dict(visible=False, range=[0, r.receita.max() * 1.3]))
    with c1:
        mostrar(fig, 340)
    m = g.sort_values("margem")
    fig = go.Figure(go.Bar(x=m.margem, y=m.index, orientation="h", marker_color=[COR_CANAL[i] for i in m.index],
                           text=[pct(x) for x in m.margem], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: margem de %{text}<extra></extra>"))
    fig.update_layout(title="Margem líquida por canal", xaxis=dict(visible=False, range=[0, max(60, m.margem.max() * 1.15)]))
    with c2:
        mostrar(fig, 340)
    melhor, pior = g.margem.idxmax(), g.margem.idxmin()
    leitura(f"{g.receita.idxmax()} traz a maior receita ({moeda(g.receita.max())}). A melhor margem é a de {melhor} ({pct(g.margem[melhor])}) "
            f"e a pior, a de {pior} ({pct(g.margem[pior])}): a mesma venda rende bem menos onde a comissão é maior. "
            "A pergunta certa é “onde eu fico com mais?”, e não “onde eu vendo mais?”.")
    t = g.sort_values("receita", ascending=False).reset_index()
    st.dataframe(pd.DataFrame({"Canal": t.canal, "Pedidos": t.pedidos.map(num), "Receita": t.receita.map(moeda),
                               "Lucro": t.lucro.map(moeda), "Margem": t.margem.map(pct), "Ticket mediano": t.ticket.map(moeda)}),
                 hide_index=True, width="stretch")

with abas[1]:
    gran = st.radio("Agrupar por", ["mês", "semana"], horizontal=True, key="gran")
    regra = "MS" if gran == "mês" else "W-MON"
    s = v.set_index("data_pedido").resample(regra).agg(receita=("valor_itens", "sum"), lucro=("lucro_liquido", "sum")).reset_index()
    fig = go.Figure()
    fig.add_scatter(x=s.data_pedido, y=s.receita, name="Receita", mode="lines+markers", line=dict(color=SERIE[0], width=2), marker=dict(size=7),
                    hovertemplate="%{x|%d/%m/%Y}: R$ %{y:,.0f}<extra>Receita</extra>")
    fig.add_scatter(x=s.data_pedido, y=s.lucro, name="Lucro líquido", mode="lines+markers", line=dict(color=SERIE[1], width=2), marker=dict(size=7),
                    hovertemplate="%{x|%d/%m/%Y}: R$ %{y:,.0f}<extra>Lucro líquido</extra>")
    fig.update_layout(title=f"Receita e lucro líquido por {gran}", yaxis=dict(tickprefix="R$ ", rangemode="tozero"), xaxis=dict(tickformat="%m/%Y", hoverformat="%d/%m/%Y"), hovermode="x unified")
    mostrar(fig, 400)
    leitura("Há dois movimentos misturados: uma tendência de alta e picos sazonais (Dia das Mães, Black Friday, Natal e as datas 9.9, 10.10, 11.11). "
            "Por isso comparar “antes e depois” sem um grupo de controle engana; veja a página Efeito Atria. "
            "Novembro de 2026 está incompleto: os dados terminam no dia 20.")

with abas[2]:
    x = v.valor_itens
    escala = st.radio("Escala do eixo", ["reais", "log10"], horizontal=True, key="esc")
    xs = x if escala == "reais" else np.log10(x)
    fig = go.Figure(go.Histogram(x=xs, nbinsx=50, marker_color=SERIE[1], marker_line=dict(color="#222222", width=1),
                                 hovertemplate="%{x}: %{y} pedidos<extra></extra>"))
    med = x.median() if escala == "reais" else np.log10(x.median())
    fig.add_vline(x=med, line=dict(color="#fdfdfd", dash="dash", width=1.5), annotation_text=f"mediana {moeda(x.median())}",
                  annotation_position="top right")
    fig.update_layout(title="Valor do pedido" + (" (log10)" if escala == "log10" else " (R$)"), yaxis_title="pedidos", bargap=0)
    mostrar(fig, 380)
    leitura(f"Média de {moeda(x.mean())} e mediana de {moeda(x.median())} (assimetria {num(x.skew(), 2)}): poucos pedidos grandes puxam a média para cima, "
            "então a mediana é a medida honesta do pedido típico. Em log, a distribuição fica quase simétrica.")

with abas[3]:
    canal = st.segmented_control("Canal de atendimento", ["Todos", "WhatsApp", "Instagram"], default="Todos", key="canal_at")
    c = conv.dropna(subset=["tempo_primeira_resposta_min", "converteu_7d"]).copy()
    if canal and canal != "Todos":
        c = c[c.canal == canal.lower()]
    c["faixa"] = pd.cut(c.tempo_primeira_resposta_min, [0, 15, 60, 240, 1440, 1e6],
                        labels=["até 15 min", "15–60 min", "1–4 h", "4–24 h", "mais de 24 h"])
    t = c.groupby("faixa", observed=True).converteu_7d.agg(["mean", "size"]).reset_index()
    pouco = t["size"] < 30
    fig = go.Figure(go.Bar(x=t.faixa.astype(str), y=100 * t["mean"], marker_color=[NEUTRO if p else SERIE[1] for p in pouco],
                           text=[pct(100 * m) for m in t["mean"]], textposition="outside", cliponaxis=False,
                           customdata=t["size"], hovertemplate="%{x}: %{text} de %{customdata} conversas viram pedido<extra></extra>"))
    fig.update_layout(title="Conversas que viram pedido em 7 dias, por tempo até a 1ª resposta", yaxis=dict(title="%", range=[0, 60]))
    c1, c2 = st.columns(2)
    with c1:
        mostrar(fig, 460)
        if pouco.any():
            st.caption("Barras em cinza têm menos de 30 conversas: leia com cuidado.")
    c["log_resp"] = np.log1p(c.tempo_primeira_resposta_min)
    cols = {"log_resp": "tempo resp. (log)", "cliente_recorrente": "recorrente", "valor_historico": "valor histórico",
            "msgs_cliente": "mensagens", "enviou_midia": "enviou mídia", "converteu_7d": "virou pedido"}
    cm = c[list(cols)].astype(float).corr().rename(index=cols, columns=cols)
    fig = go.Figure(go.Heatmap(z=cm.values, x=list(cm.columns), y=list(cm.index), zmin=-1, zmax=1,
                               colorscale=[[0, SERIE[3]], [0.5, "#3d3d3d"], [1, SERIE[2]]],
                               text=np.round(cm.values, 2), texttemplate="%{text}", hovertemplate="%{y} × %{x}: %{z:.2f}<extra></extra>"))
    fig.update_layout(title="Correlações", yaxis=dict(autorange="reversed"), xaxis=dict(tickangle=-35))
    with c2:
        mostrar(fig, 460)
    if len(t) >= 2:
        leitura(f"Quem recebe resposta em até 15 minutos vira pedido em {pct(100 * t['mean'].iloc[0])} dos casos; quem espera mais de 24 h, em "
                f"{pct(100 * t['mean'].iloc[-1])}. A correlação do tempo de resposta com a venda é negativa mas fraca, porque a intenção da conversa "
                "(compra, dúvida, reclamação) pesa mais; a regressão logística separa os efeitos.")

with abas[4]:
    if post.empty:
        st.warning("Não há posts com esses filtros.")
    else:
        g = post.groupby("tipo").agg(posts=("post_id", "size"), conversas=("conversas_48h_atribuidas", "mean"), alcance=("alcance", "median"))
        nomes = {"reels": "Reels", "carrossel": "Carrossel", "foto": "Foto"}
        g = g.rename(index=nomes).sort_values("conversas")
        c1, c2 = st.columns(2)
        fig = go.Figure(go.Bar(x=g.conversas, y=g.index, orientation="h", marker_color=SERIE[1],
                               text=[num(x, 1) for x in g.conversas], textposition="outside", cliponaxis=False,
                               customdata=g.posts, hovertemplate="%{y}: %{text} conversas por post (%{customdata} posts)<extra></extra>"))
        fig.update_layout(title="Conversas abertas em 48 h, por post", xaxis=dict(visible=False, range=[0, g.conversas.max() * 1.2]))
        with c1:
            mostrar(fig, 300)
        corr = post[["salv_comp", "curtidas", "comentarios", "alcance"]].corrwith(post.conversas_48h_atribuidas)
        corr.index = ["salvamentos + compartilhamentos", "curtidas", "comentários", "alcance"]
        corr = corr.sort_values()
        fig = go.Figure(go.Bar(x=corr.values, y=corr.index, orientation="h", marker_color=SERIE[0],
                               text=[num(x, 2) for x in corr.values], textposition="outside", cliponaxis=False,
                               hovertemplate="%{y}: %{text}<extra></extra>"))
        fig.update_layout(title="Correlação de cada sinal com as conversas", xaxis=dict(visible=False, range=[0, 1.12]))
        with c2:
            mostrar(fig, 300)
        leitura("Reels e carrosséis geram muito mais conversas do que foto. Salvamentos e compartilhamentos acompanham as conversas mais de perto "
                "do que curtidas, que sobem junto com o alcance. A regressão múltipla mostra qual sinal se sustenta quando os três entram juntos.")

rodape()
