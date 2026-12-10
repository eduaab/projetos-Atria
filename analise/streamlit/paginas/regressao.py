import numpy as np
import pandas as pd
import plotly.graph_objects as go
import statsmodels.api as sm
import statsmodels.formula.api as smf
import streamlit as st
from scipy import stats
from statsmodels.stats.outliers_influence import variance_inflation_factor as vif

from comum import NEUTRO, SERIE, filtros, leitura, mostrar, num, pct, rodape

f = filtros()
post, conv = f["post"], f["conv"]
st.title("Regressão")
aba_a, aba_b = st.tabs(["A · Post → conversas (linear)", "B · Tempo de resposta → venda (logística)"])

with aba_a:
    if len(post) < 30:
        st.warning("Poucos posts com esses filtros.")
    else:
        opcoes = {"salvamentos + compartilhamentos": "salv_comp", "curtidas": "curtidas", "comentários": "comentarios", "alcance": "alcance"}
        rot = st.selectbox("Variável explicativa", list(opcoes), key="xreg")
        x = opcoes[rot]
        m = smf.ols(f"conversas_48h_atribuidas ~ {x}", post).fit()
        b, ic = m.params[x], m.conf_int().loc[x]
        c = st.columns(3)
        c[0].metric("Inclinação", num(b, 4), help="conversas a mais para cada unidade a mais da variável")
        c[1].metric("Intervalo de 95%", f"{num(ic[0], 4)} a {num(ic[1], 4)}")
        c[2].metric("R²", num(m.rsquared, 2))
        xs = np.linspace(0, post[x].max(), 100)
        fig = go.Figure()
        fig.add_scatter(x=post[x], y=post.conversas_48h_atribuidas, mode="markers", name="posts",
                        marker=dict(size=8, color=SERIE[1], opacity=0.6),
                        hovertemplate=rot + ": %{x}<br>conversas: %{y}<extra></extra>")
        fig.add_scatter(x=xs, y=m.params.Intercept + b * xs, mode="lines", name="linha de tendência (MQO)",
                        line=dict(color=SERIE[2], width=2.5), hoverinfo="skip")
        fig.update_layout(title=f"Conversas em 48 h × {rot}", xaxis_title=rot, yaxis_title="conversas em 48 h")
        mostrar(fig, 420)

        st.subheader("Análise de resíduos")
        res, fit = m.resid, m.fittedvalues
        c1, c2, c3 = st.columns(3)
        fig = go.Figure(go.Scatter(x=fit, y=res, mode="markers", marker=dict(size=7, color=SERIE[0], opacity=0.6),
                                   hovertemplate="ajustado %{x:.1f}<br>resíduo %{y:.1f}<extra></extra>"))
        fig.add_hline(y=0, line=dict(color="#fdfdfd", width=1))
        fig.update_layout(title="Resíduos × valor ajustado", xaxis_title="ajustado", yaxis_title="resíduo")
        with c1:
            mostrar(fig, 320)
        fig = go.Figure(go.Histogram(x=res, nbinsx=40, marker_color=SERIE[1], marker_line=dict(color="#222222", width=1)))
        fig.update_layout(title="Distribuição dos resíduos", xaxis_title="resíduo", yaxis_title="posts", bargap=0)
        with c2:
            mostrar(fig, 320)
        (teo, obs), (inc, intc, _) = stats.probplot(res, dist="norm")
        fig = go.Figure()
        fig.add_scatter(x=teo, y=obs, mode="markers", marker=dict(size=6, color=SERIE[0], opacity=0.5), name="resíduos",
                        hovertemplate="teórico %{x:.2f}<br>observado %{y:.1f}<extra></extra>")
        fig.add_scatter(x=teo, y=intc + inc * teo, mode="lines", line=dict(color=SERIE[2], width=2), name="normal", hoverinfo="skip")
        fig.update_layout(title="QQ-plot", xaxis_title="quantil teórico", yaxis_title="quantil observado", showlegend=False)
        with c3:
            mostrar(fig, 320)
        leitura(f"Assimetria dos resíduos: {num(res.skew(), 2)}. O leque no primeiro gráfico (erro que cresce com o valor ajustado) e o QQ-plot em S "
                "mostram que os resíduos não são normais nem têm variância constante: a resposta é uma contagem, e posts virais criam caudas. "
                "A direção do efeito se mantém, mas os erros-padrão comuns não são confiáveis; por isso a regressão múltipla abaixo usa erros robustos (HC3).")

        st.subheader("Os três sinais juntos")
        mm = smf.ols("conversas_48h_atribuidas ~ salv_comp + curtidas + comentarios", post).fit(cov_type="HC3")
        X = post[["salv_comp", "curtidas", "comentarios"]].assign(const=1.0).values
        nomes = {"salv_comp": "salvamentos + compartilhamentos", "curtidas": "curtidas", "comentarios": "comentários"}
        tab = pd.DataFrame({"Variável": [nomes[v] for v in nomes], "Coeficiente": [num(mm.params[v], 4) for v in nomes],
                            "p-valor": [num(mm.pvalues[v], 3) for v in nomes], "VIF": [num(vif(X, i), 1) for i in range(3)]})
        st.dataframe(tab, hide_index=True, width="stretch")
        st.caption("Erros-padrão robustos (HC3). VIF acima de 10 indica variáveis que andam juntas e que o modelo não consegue separar.")

with aba_b:
    c = conv.dropna(subset=["tempo_primeira_resposta_min", "converteu_7d"]).copy()
    if len(c) < 500:
        st.warning("Poucas conversas com esses filtros.")
        st.stop()
    c["converteu_7d"] = c.converteu_7d.astype(int)
    c["log_resp"] = np.log1p(c.tempo_primeira_resposta_min / 5)
    c["noite"] = c.hora.between(17, 22).astype(int)
    ml = smf.logit("converteu_7d ~ log_resp + C(intencao) + C(canal) + cliente_recorrente + origem_post + noite + np.log1p(valor_historico)", c).fit(disp=0)
    orr = np.exp(ml.params["log_resp"] * np.log(2))
    st.markdown("Cada conversa vira pedido ou não. A regressão logística estima o efeito do tempo de resposta **mantendo fixos** intenção, canal, "
                "cliente recorrente, origem em post, horário e valor histórico.")
    intencoes = {"compra": "Quer comprar", "duvida_produto": "Dúvida sobre produto", "pos_venda": "Pós-venda",
                 "reclamacao": "Reclamação", "troca_devolucao": "Troca ou devolução"}
    k = st.columns(4)
    intencao = k[0].selectbox("Intenção", list(intencoes), format_func=intencoes.get)
    canais = sorted(c.canal.unique(), reverse=True)
    canal = k[1].selectbox("Canal", canais, format_func=lambda s: {"whatsapp": "WhatsApp", "instagram": "Instagram"}.get(s, s))
    recorrente = k[2].toggle("Cliente recorrente")
    veio_post = k[3].toggle("Veio de um post")
    g = np.linspace(1, 1440, 200)
    base = pd.DataFrame({"tempo_primeira_resposta_min": g, "log_resp": np.log1p(g / 5), "intencao": intencao, "canal": canal,
                         "cliente_recorrente": int(recorrente), "origem_post": int(veio_post), "noite": 1,
                         "valor_historico": c.valor_historico.median() if recorrente else 0.0})
    pr = ml.predict(base)
    fig = go.Figure(go.Scatter(x=g / 60, y=100 * pr, mode="lines", line=dict(color=SERIE[1], width=2.5),
                               hovertemplate="%{x:.1f} h até responder: %{y:.0f}% de chance<extra></extra>"))
    fig.add_vline(x=1, line=dict(color=NEUTRO, dash="dash", width=1), annotation_text="1 hora", annotation_position="top right")
    fig.update_layout(title="Chance de a conversa virar pedido × horas até a 1ª resposta", xaxis_title="horas até a 1ª resposta",
                      yaxis=dict(title="chance (%)", rangemode="tozero"))
    c1, c2 = st.columns([3, 2])
    with c1:
        mostrar(fig, 400)
    with c2:
        st.metric("Dobrar o tempo de resposta multiplica as chances por", num(orr, 2))
        st.metric("Pseudo-R² (McFadden)", num(ml.prsquared, 3))
        leitura(f"Com os outros fatores fixos, dobrar o tempo de resposta multiplica as chances de venda por ~{num(orr, 2)}. "
                f"Neste cenário, a chance cai de {pct(100 * pr.iloc[0], 0)} (resposta no primeiro minuto) para {pct(100 * pr.iloc[-1], 0)} (24 h). "
                "A queda é mais forte nas primeiras horas: daí a regra “responder em até 1 hora”.")
    coefs = ml.summary2().tables[1][["Coef.", "P>|z|"]].rename(columns={"Coef.": "Coeficiente", "P>|z|": "p-valor"})
    with st.expander("Coeficientes do modelo"):
        st.dataframe(coefs.round(3), width="stretch")
    st.caption("Regressão mostra associação. A leitura causal do tempo de resposta se apoia no desenho com loja de controle (página Efeito Atria).")
rodape()
