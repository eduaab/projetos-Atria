import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from comum import SERIE, filtros, leitura, moeda, mostrar, num, pct, rodape

VARS = ["recência", "pedidos (log)", "gasto (log)", "ticket (log)", "desconto", "canais"]
NOMES4 = ["Recorrentes omnichannel", "Ocasionais de ticket alto", "Compra única de ticket baixo", "Caçadores de desconto"]


@st.cache_data(show_spinner="Agrupando clientes...")
def preparar(ped):
    vv = ped[ped.status != "CANCELADO"].dropna(subset=["cliente_id"])
    ref = ped.data_pedido.max()
    rfm = vv.groupby("cliente_id").agg(recencia_dias=("data_pedido", lambda s: (ref - s.max()).days), pedidos=("pedido_id", "size"),
                                       gasto=("valor_itens", "sum"), ticket=("valor_itens", "mean"), desconto=("desconto_pct", "mean"),
                                       canais=("canal", "nunique"))
    Z = StandardScaler().fit_transform(np.column_stack([rfm.recencia_dias, np.log1p(rfm.pedidos), np.log1p(rfm.gasto), np.log1p(rfm.ticket),
                                                        rfm.desconto.fillna(0), rfm.canais]))
    sil = {k: silhouette_score(Z, KMeans(k, n_init=10, random_state=42).fit(Z).labels_, sample_size=min(5000, len(Z)), random_state=0)
           for k in range(2, 7)}
    return rfm, Z, sil


def nomear(perfil):
    """Dá nome aos 4 grupos pelo perfil, não pelo número que o k-means sorteou."""
    resto = list(perfil.index)
    omni = perfil.loc[resto, "canais"].idxmax(); resto.remove(omni)
    desc = perfil.loc[resto, "desconto"].idxmax(); resto.remove(desc)
    barato = perfil.loc[resto, "ticket"].idxmin(); resto.remove(barato)
    return {omni: NOMES4[0], resto[0]: NOMES4[1], barato: NOMES4[2], desc: NOMES4[3]}


f = filtros()
st.title("Segmentos de clientes")
st.markdown("Cada cliente vira um vetor com **recência, número de pedidos, gasto total, ticket médio, desconto médio e número de canais** em que comprou. "
            "Pedidos, gasto e ticket entram em log (caudas longas) e tudo é padronizado, porque o k-means usa distância.")

rfm, Z, sil = preparar(f["ped"])
if len(rfm) < 50:
    st.warning("Poucos clientes com esses filtros para agrupar.")
    st.stop()

c1, c2 = st.columns([1, 2])
with c1:
    k = st.slider("Número de grupos (k)", 2, 6, 4)
    fig = go.Figure(go.Scatter(x=list(sil), y=list(sil.values()), mode="lines+markers", line=dict(color=SERIE[1], width=2),
                               marker=dict(size=[13 if kk == k else 8 for kk in sil], color=[SERIE[0] if kk == k else SERIE[1] for kk in sil]),
                               hovertemplate="k = %{x}: silhueta %{y:.3f}<extra></extra>"))
    fig.update_layout(title="Silhueta por número de grupos", xaxis=dict(dtick=1, title="k"), yaxis=dict(title="silhueta"))
    mostrar(fig, 300)
    st.caption("Silhueta perto de 1 = grupos bem separados; perto de 0 = grupos que se sobrepõem.")

km = KMeans(k, n_init=10, random_state=42).fit(Z)
rfm = rfm.assign(grupo=km.labels_)
perfil = rfm.groupby("grupo").agg(clientes=("pedidos", "size"), recencia=("recencia_dias", "median"), pedidos=("pedidos", "mean"),
                                  gasto=("gasto", "median"), ticket=("ticket", "median"), desconto=("desconto", "mean"), canais=("canais", "mean"))
nomes = nomear(perfil) if k == 4 else {g: f"Grupo {i + 1}" for i, g in enumerate(perfil.sort_values("gasto", ascending=False).index)}
ordem = NOMES4 if k == 4 else [f"Grupo {i + 1}" for i in range(k)]
cor = {n: SERIE[i % len(SERIE)] for i, n in enumerate(ordem)}
rfm["segmento"] = rfm.grupo.map(nomes)
perfil.index = perfil.index.map(nomes)
perfil = perfil.loc[ordem]

pca = PCA(2).fit(Z)
P = pca.transform(Z)
ev = pca.explained_variance_ratio_
idx = np.random.default_rng(0).choice(len(P), min(4000, len(P)), replace=False)
fig = go.Figure()
for n in ordem:
    m = rfm.segmento.values[idx] == n
    fig.add_scatter(x=P[idx][m, 0], y=P[idx][m, 1], mode="markers", name=n, marker=dict(size=6, color=cor[n], opacity=0.55),
                    hovertemplate=n + "<extra></extra>")
fig.update_layout(title=f"Clientes no plano das 2 componentes principais (amostra de {num(len(idx))})",
                  xaxis_title=f"PC1 · {pct(100 * ev[0], 0)} da variância", yaxis_title=f"PC2 · {pct(100 * ev[1], 0)}")
with c2:
    mostrar(fig, 440)

st.subheader("Perfil de cada segmento")
st.dataframe(pd.DataFrame({"Segmento": perfil.index, "Clientes": perfil.clientes.map(num),
                           "Dias desde a última compra (mediana)": perfil.recencia.map(num),
                           "Pedidos (média)": perfil.pedidos.map(lambda x: num(x, 1)), "Gasto total (mediana)": perfil.gasto.map(moeda),
                           "Ticket (mediana)": perfil.ticket.map(moeda), "Desconto médio": (100 * perfil.desconto).map(pct),
                           "Canais (média)": perfil.canais.map(lambda x: num(x, 1))}), hide_index=True, width="stretch")

c1, c2 = st.columns(2)
cargas = pd.DataFrame(pca.components_.T, index=VARS, columns=["PC1", "PC2"])
fig = go.Figure(go.Heatmap(z=cargas.values, x=cargas.columns, y=cargas.index, zmin=-1, zmax=1,
                           colorscale=[[0, SERIE[3]], [0.5, "#3d3d3d"], [1, SERIE[2]]], text=np.round(cargas.values, 2),
                           texttemplate="%{text}", hovertemplate="%{y} em %{x}: %{z:.2f}<extra></extra>"))
fig.update_layout(title="Peso de cada variável nas componentes", yaxis=dict(autorange="reversed"))
with c1:
    mostrar(fig, 360)
with c2:
    if k == 4:
        o = perfil.loc[NOMES4[0]]
        d = perfil.loc[NOMES4[3]]
        leitura(f"Com k = 4 os grupos viram perfis acionáveis. **Recorrentes omnichannel** ({num(o.clientes)} clientes) fazem {num(o.pedidos, 1)} pedidos em média "
                f"e compram em {num(o.canais, 1)} canais: são os que mais precisam da identidade unificada da Atria. **Caçadores de desconto** "
                f"({num(d.clientes)}) têm desconto médio de {pct(100 * d.desconto)} e estão há {num(d.recencia)} dias sem comprar: alvo natural de reativação. "
                f"A PC1 ({pct(100 * ev[0], 0)}) é um eixo de fidelidade (pedidos, gasto e canais juntos); a PC2 opõe ticket alto a desconto e canais. "
                f"A silhueta ({num(sil[4], 2)}) mostra grupos que se sobrepõem: são tendências, não fronteiras rígidas.")
    else:
        leitura(f"Com k = {k}, a silhueta é {num(sil[k], 2)}. A maior silhueta está em k = 2, mas dois grupos só separam “quem volta” de “quem não volta”. "
                "Escolhemos k = 4 na análise principal: é o menor número que gera perfis acionáveis, com silhueta parecida com a de 3, 5 e 6.")
rodape()
