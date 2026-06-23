import os

import pandas as pd
import requests
import streamlit as st


URL_API = os.getenv("API_URL", "http://localhost:8000/api/v1")

st.set_page_config(page_title="DataFlow Sentinel", layout="wide")
st.title("DataFlow Sentinel")
st.caption("Monitoramento de pipelines e qualidade de dados")

if st.button("Executar pipeline de vendas", type="primary"):
    resposta = requests.post(f"{URL_API}/pipelines/sales/run", timeout=30)
    if resposta.ok:
        st.success(f"Pipeline executado: run #{resposta.json()['id']}")
    else:
        st.error(resposta.text)

try:
    resposta_execucoes = requests.get(f"{URL_API}/runs", timeout=10)
    resposta_resumo = requests.get(f"{URL_API}/quality/summary", timeout=10)
    resposta_execucoes.raise_for_status()
    resposta_resumo.raise_for_status()

    execucoes = pd.DataFrame(resposta_execucoes.json())
    resumo = pd.DataFrame(resposta_resumo.json())

    if not execucoes.empty:
        col1, col2, col3 = st.columns(3)
        col1.metric("Execuções", len(execucoes))
        col2.metric("Registros processados", int(execucoes["records_processed"].sum()))
        col3.metric("Problemas encontrados", int(execucoes["issues_found"].sum()))
        st.subheader("Histórico de execuções")
        st.dataframe(execucoes, use_container_width=True, hide_index=True)

    if not resumo.empty:
        st.subheader("Problemas por regra")
        st.bar_chart(resumo.set_index("rule_code")["total"])
        st.dataframe(resumo, use_container_width=True, hide_index=True)
except requests.RequestException:
    st.info("Inicie a API para visualizar os indicadores.")
