import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix, f1_score, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score, roc_curve)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from comum import NEUTRO, SERIE, carregar, leitura, mostrar, num, pct, rodape

CORTE = pd.Timestamp("2026-07-01")


@st.cache_resource(show_spinner="Treinando o modelo de conversa...")
def modelo_conversa():
    _, conv, *_ = carregar()
    c = conv.dropna(subset=["converteu_7d"]).copy()
    c["y"] = c.converteu_7d.astype(int)
    c["log_resp"] = np.log1p(c.tempo_primeira_resposta_min.fillna(14400))
    num_ = ["log_resp", "hora", "dia_semana", "cliente_recorrente", "valor_historico", "msgs_cliente", "enviou_midia", "origem_post"]
    cat = ["intencao", "canal"]
    tr, te = c[c.iniciada_em < CORTE], c[c.iniciada_em >= CORTE]
    pre = ColumnTransformer([("n", StandardScaler(), num_), ("c", OneHotEncoder(handle_unknown="ignore"), cat)])
    modelos = {
        "Baseline (intenção e canal)": make_pipeline(ColumnTransformer([("c", OneHotEncoder(handle_unknown="ignore"), cat)]),
                                                        LogisticRegression(max_iter=500)),
        "Regressão logística": make_pipeline(pre, LogisticRegression(max_iter=1000)),
        "Gradient boosting": make_pipeline(pre, HistGradientBoostingClassifier(max_depth=4, learning_rate=.06, max_iter=200, random_state=0)),
    }
    probs = {}
    for n, m in modelos.items():
        m.fit(tr[num_ + cat], tr.y)
        probs[n] = m.predict_proba(te[num_ + cat])[:, 1]
    ptr = modelos["Regressão logística"].predict_proba(tr[num_ + cat])[:, 1]
    ths = np.linspace(.05, .8, 76)
    limiar = float(ths[int(np.argmax([f1_score(tr.y, ptr >= t) for t in ths]))])
    return te.y.values, probs, "Regressão logística", limiar, len(tr), len(te)


@st.cache_resource(show_spinner="Treinando o modelo de reclamação...")
def modelo_reclamacao():
    ped, _, _, cli, rec, _ = carregar()
    d = ped.merge(cli[["cliente_id", "omnichannel"]], on="cliente_id", how="left")
    d = d[(d.status != "CANCELADO") & (d.data_pedido < pd.Timestamp("2026-10-20"))].copy()
    d["y"] = d.pedido_id.isin(rec.pedido_id).astype(int)
    d["espera_envio_h"] = (d.data_envio - d.data_pedido).dt.total_seconds() / 3600
    d["espera_envio_h"] = d.espera_envio_h.fillna(d.espera_envio_h.median())
    d["omni"] = d.omnichannel.astype(int)
    d["tem_evento"] = d.evento.notna().astype(int)
    num_ = ["valor_itens", "desconto_pct", "qtd_itens", "espera_envio_h", "atrasado", "omni", "tem_evento"]
    cat = ["categoria_principal", "canal"]
    tr, te = d[d.data_pedido < CORTE], d[d.data_pedido >= CORTE]
    pre = ColumnTransformer([("n", StandardScaler(), num_), ("c", OneHotEncoder(handle_unknown="ignore"), cat)])
    lr = make_pipeline(pre, LogisticRegression(max_iter=1000, class_weight="balanced")).fit(tr[num_ + cat], tr.y)
    gb = make_pipeline(pre, HistGradientBoostingClassifier(max_depth=3, learning_rate=.05, max_iter=150, random_state=0)).fit(tr[num_ + cat], tr.y)
    probs = {"Regressão logística": lr.predict_proba(te[num_ + cat])[:, 1], "Gradient boosting": gb.predict_proba(te[num_ + cat])[:, 1]}
    ptr = lr.predict_proba(tr[num_ + cat])[:, 1]
    limiar = float(np.quantile(ptr[tr.y == 1], .40))
    atraso = (te.groupby("atrasado").y.mean() * 100).to_dict()
    return te.y.values, probs, "Regressão logística", limiar, len(tr), len(te), atraso


def painel(y, probs, escolhido, limiar_padrao, rotulos, chave):
    p = probs[escolhido]
    lim = st.slider("Limiar de decisão", 0.01, 0.99, round(limiar_padrao, 3), 0.001, format="%.3f", key=chave,
                    help=f"Acima do limiar, o modelo diz “{rotulos[1]}”. O valor inicial foi escolhido só com os dados de treino.")
    yh = (p >= lim).astype(int)
    met = dict(Acurácia=accuracy_score(y, yh), Precisão=precision_score(y, yh, zero_division=0), Recall=recall_score(y, yh), F1=f1_score(y, yh))
    cols = st.columns(6)
    for col, (n, v) in zip(cols, met.items()):
        col.metric(n, num(v, 3))
    cols[4].metric("AUC-ROC", num(roc_auc_score(y, p), 3))
    cols[5].metric("Precisão média (AP)", num(average_precision_score(y, p), 3), help=f"Acaso: {num(y.mean(), 3)}")

    c2, c3 = st.columns(2)
    cm = confusion_matrix(y, yh)
    txt = [[f"{num(cm[i, j])}<br>{pct(100 * cm[i, j] / cm.sum())}" for j in range(2)] for i in range(2)]
    fig = go.Figure(go.Heatmap(z=cm, x=[f"previsto: {r}" for r in rotulos], y=[f"real: {r}" for r in rotulos], text=txt,
                               texttemplate="%{text}", colorscale=[[0, "#2b2b2b"], [1, SERIE[1]]], showscale=False,
                               hovertemplate="%{y}, %{x}: %{z}<extra></extra>"))
    fig.update_layout(title="Matriz de confusão (teste)", yaxis=dict(autorange="reversed"))
    figcm = fig

    fig = go.Figure()
    for i, (n, pp) in enumerate(probs.items()):
        fpr, tpr, _ = roc_curve(y, pp)
        fig.add_scatter(x=fpr, y=tpr, mode="lines", name=f"{n} · AUC {num(roc_auc_score(y, pp), 2)}", line=dict(color=SERIE[i], width=2))
    tn, fp, fn, tp = cm.ravel()
    fig.add_scatter(x=[fp / (fp + tn)], y=[tp / (tp + fn)], mode="markers", name="limiar atual",
                    marker=dict(size=12, color="#fdfdfd", line=dict(color="#222222", width=2)))
    fig.add_scatter(x=[0, 1], y=[0, 1], mode="lines", name="acaso", line=dict(color=NEUTRO, dash="dot", width=1))
    fig.update_layout(title="Curva ROC", xaxis_title="falsos positivos", yaxis_title="verdadeiros positivos",
                      legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="left", x=0))
    with c2:
        mostrar(fig, 470)

    fig = go.Figure()
    for i, (n, pp) in enumerate(probs.items()):
        pr, rc, _ = precision_recall_curve(y, pp)
        fig.add_scatter(x=rc, y=pr, mode="lines", name=f"{n} · AP {num(average_precision_score(y, pp), 2)}", line=dict(color=SERIE[i], width=2))
    fig.add_scatter(x=[met["Recall"]], y=[met["Precisão"]], mode="markers", name="limiar atual",
                    marker=dict(size=12, color="#fdfdfd", line=dict(color="#222222", width=2)))
    fig.add_hline(y=y.mean(), line=dict(color=NEUTRO, dash="dot", width=1), annotation_text="acaso", annotation_position="bottom right")
    fig.update_layout(title="Precisão × recall", xaxis_title="recall", yaxis=dict(title="precisão", range=[0, 1.02]),
                      legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="left", x=0))
    with c3:
        mostrar(fig, 470)
    c1, c4 = st.columns(2)
    with c1:
        mostrar(figcm, 340)
    return met, cm, lim, c4


st.title("Classificadores")
st.markdown("Divisão **temporal**: os modelos treinam com dados até junho de 2026 e são avaliados no período seguinte, como seria no uso real. "
            "Mexa no **limiar** para ver a troca entre precisão e recall; o ponto branco mostra onde o limiar atual cai em cada curva.")
aba1, aba2 = st.tabs(["Modelo 1 · a conversa vira pedido?", "Modelo 2 · o pedido vira reclamação?"])

with aba1:
    y, probs, esc, lim0, ntr, nte = modelo_conversa()
    st.caption(f"{num(ntr)} conversas no treino e {num(nte)} no teste · {pct(100 * y.mean())} das conversas do teste viraram pedido em 7 dias.")
    met, cm, lim, lado = painel(y, probs, esc, lim0, ["não vira", "vira"], "lim1")
    lado.markdown("<br><br>", unsafe_allow_html=True)
    with lado:
        leitura(f"Com limiar {num(lim, 2)}, das conversas que o modelo marca como “vai virar”, {pct(100 * met['Precisão'], 0)} viram (precisão), e ele encontra "
            f"{pct(100 * met['Recall'], 0)} das que viraram (recall). A acurácia engana: como só {pct(100 * y.mean(), 0)} viram pedido, chutar “não vira” "
            f"sempre já acertaria {pct(100 * (1 - y.mean()), 0)}. **Uso na Atria:** ordenar a fila de mensagens paradas. Responder primeiro a quem não ia "
            "comprar custa pouco; deixar passar quem ia comprar custa uma venda. Por isso o limiar favorece o recall. A logística empata com o boosting "
            "e foi a escolhida por ser mais simples de explicar e de calcular dentro do app (em Java).")

with aba2:
    y, probs, esc, lim0, ntr, nte, atraso = modelo_reclamacao()
    st.caption(f"{num(ntr)} pedidos no treino e {num(nte)} no teste · {pct(100 * y.mean())} dos pedidos do teste viraram reclamação.")
    met, cm, lim, lado = painel(y, probs, esc, lim0, ["ok", "reclamação"], "lim2")
    lado.markdown("<br><br>", unsafe_allow_html=True)
    with lado:
        leitura(f"Classe rara: compare a precisão média ({num(average_precision_score(y, probs[esc]), 3)}) com o acaso ({num(y.mean(), 3)}). O modelo fica acima do acaso, "
            "mas é **fraco**: reclamação depende de coisas que a Atria não vê (qualidade da peça, expectativa do cliente). Conclusão: não decidir nada "
            f"automaticamente com ele. O que o lojista controla é o prazo: no teste, a reclamação é de {pct(atraso.get(1, 0))} com envio atrasado "
            f"contra {pct(atraso.get(0, 0))} no prazo.")
rodape()
