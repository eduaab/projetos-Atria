"""Atria · Análise e Visualização de Dados (vitrine analítica em Streamlit).

Rodar a partir da raiz do repositório:
    streamlit run analise/streamlit/app.py
"""
import streamlit as st

st.set_page_config(page_title="Atria · Análise de dados", page_icon=":material/insights:", layout="wide")

paginas = [
    st.Page("paginas/inicio.py", title="Início", icon=":material/home:", default=True),
    st.Page("paginas/preparacao.py", title="Preparação dos dados", icon=":material/cleaning_services:"),
    st.Page("paginas/exploratoria.py", title="Análise exploratória", icon=":material/query_stats:"),
    st.Page("paginas/segmentos.py", title="Segmentos de clientes", icon=":material/group_work:"),
    st.Page("paginas/regressao.py", title="Regressão", icon=":material/trending_up:"),
    st.Page("paginas/classificadores.py", title="Classificadores", icon=":material/rule:"),
    st.Page("paginas/efeito.py", title="Efeito Atria", icon=":material/compare_arrows:"),
]
st.navigation(paginas).run()
