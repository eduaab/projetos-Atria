import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from comum import DOCS, NEUTRO, SERIE, leitura, mostrar, num, rodape

st.title("Preparação dos dados")
st.markdown(
    "Os dados brutos imitam as exportações reais de cada plataforma, com os problemas que elas têm: "
    "valores em texto (`R$ 1.234,56`), 20 nomes de status diferentes, datas em UTC e no horário local, "
    "webhooks reenviados, a mesma pessoa cadastrada em dois canais e tempos de resposta com unidades misturadas. "
    "O script `prep.py` limpa tudo e registra cada passo."
)

log = pd.read_csv(DOCS / "log_preparacao.csv")
chk = json.loads((DOCS / "checagens_qualidade.json").read_text(encoding="utf-8"))

st.subheader("Linhas antes e depois da limpeza")
tabelas = {"pedidos": "Pedidos", "clientes": "Clientes"}
cols = st.columns(2)
for col, (t, rotulo) in zip(cols, tabelas.items()):
    d = log[log.tabela == t]
    inicio = int(d.linhas_antes.iloc[0])
    remov = d[d.afetadas.notna() & (d.linhas_antes != d.linhas_depois)]
    fim = int(d.linhas_depois.iloc[-1])
    curtos = {"remover linhas 100% repetidas": "Linhas<br>repetidas", "remover pedidos com cliente inexistente": "Cliente<br>inexistente",
              "unificar mesma pessoa cadastrada em dois canais": "Mesma pessoa<br>em dois canais"}
    x = [f"{rotulo}<br>na exportação"] + [curtos.get(p.split("(")[0].strip(), p) for p in remov.passo] + [f"{rotulo}<br>limpos"]
    y = [inicio] + [-int(a) for a in remov.afetadas] + [fim]
    fig = go.Figure(go.Waterfall(
        x=x, y=y, measure=["absolute"] + ["relative"] * len(remov) + ["total"],
        text=[num(abs(v)) for v in y], textposition="outside",
        decreasing=dict(marker=dict(color=SERIE[2])), totals=dict(marker=dict(color=SERIE[1])),
        increasing=dict(marker=dict(color=NEUTRO)), connector=dict(line=dict(color="#6f6f6f", width=1)),
        hovertemplate="%{x}: %{text} linhas<extra></extra>"))
    fig.update_layout(title=f"{rotulo}: linhas em cada passo", showlegend=False,
                      yaxis=dict(range=[0, inicio * 1.15], title="linhas"))
    with col:
        mostrar(fig, 360)

leitura("A maior perda de linhas não é erro: 2.461 cadastros eram a mesma pessoa em dois canais. Unificar isso é exatamente o que a Atria faz para o lojista. "
        "Os 30 pedidos removidos tinham cliente inexistente.")

st.subheader("Registro de cada passo")
st.dataframe(log.assign(afetadas=log.afetadas.map(lambda v: "" if pd.isna(v) else num(v))).rename(columns={"tabela": "Tabela", "passo": "Passo", "linhas_antes": "Antes", "linhas_depois": "Depois",
                                 "afetadas": "Removidas", "decisao": "Decisão e motivo"}),
             hide_index=True, width="stretch")

st.subheader("Checagens depois da limpeza")
c = st.columns(4)
c[0].metric("pedido_id único", "sim" if chk["pedido_id único"] else "não")
c[1].metric("Valores negativos", chk["valores negativos"])
c[2].metric("Datas fora de ordem", chk["envio antes do pedido"] + chk["entrega antes do envio"])
c[3].metric("Diferença de receita × verdade", "R$ " + num(chk["receita limpa vs verdade (diferença R$)"], 2))
st.caption("Como os dados são simulados, dá para comparar o resultado limpo com a “verdade” da simulação. "
           "A diferença de receita vem só dos 30 pedidos com cliente inexistente, removidos de propósito.")

st.subheader("Transformações para as análises")
st.markdown("""
| Transformação | Variável | Por quê |
|---|---|---|
| `log1p` | tempo de resposta, pedidos, gasto, ticket | Caudas longas: sem log, poucos casos extremos dominam médias e distâncias. |
| Padronização (`StandardScaler`) | numéricas dos modelos, k-means e PCA | Métodos de distância e variância não podem depender da unidade (reais × dias). |
| One-hot | intenção, canal, categoria | Variáveis nominais; números 1, 2, 3 criariam uma ordem falsa. |
| Nulo mantido | tempo de resposta impossível ou sem resposta | Inventar um valor distorceria a relação com a conversão. |
| Desconto nulo → 0 | desconto | O campo não é enviado quando não há desconto: o nulo significa zero. |
""")
rodape()
