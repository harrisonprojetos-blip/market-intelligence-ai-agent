
import streamlit as st
import pandas as pd
import plotly.express as px

# CONFIGURACAO
st.set_page_config(
    page_title="Market Intelligence Dashboard",
    page_icon="📊",
    layout="wide"
)

# FONTES DE DADOS
URL_INDICADORES = (
    "https://raw.githubusercontent.com/"
    "harrisonprojetos-blip/market-intelligence-ai-agent/"
    "main/data/indicadores.csv"
)

URL_RELATORIOS = (
    "https://raw.githubusercontent.com/"
    "harrisonprojetos-blip/market-intelligence-ai-agent/"
    "main/data/relatorios_ia.csv"
)

# CARREGAMENTO
@st.cache_data(ttl=300)
def carregar_dados():
    indicadores = pd.read_csv(URL_INDICADORES)
    relatorios = pd.read_csv(URL_RELATORIOS)

    return indicadores, relatorios

try:
    df, relatorios = carregar_dados()
except Exception as erro:
    st.error(f"Erro ao carregar os dados: {erro}")
    st.stop()

# TRATAMENTO
df["DATA"] = pd.to_datetime(df["DATA"], errors="coerce")
df["VALOR"] = pd.to_numeric(df["VALOR"], errors="coerce")
df = df.dropna(subset=["DATA", "VALOR"])

df = df.sort_values("DATA")

# CABECALHO
st.title("📊 Market Intelligence Dashboard")
st.caption(
    "Economic indicators monitoring powered by Python and Generative AI"
)

st.divider()

# FILTRO DE INDICADORES
indicadores_disponiveis = sorted(df["INDICADOR"].dropna().unique())

selecionados = st.sidebar.multiselect(
    "Selecione os indicadores",
    indicadores_disponiveis,
    default=indicadores_disponiveis
)

dados_filtrados = df[
    df["INDICADOR"].isin(selecionados)
].copy()

# KPIS
st.subheader("Economic Overview")

colunas = st.columns(len(selecionados)) if selecionados else []

for coluna, indicador in zip(colunas, selecionados):
    dados_indicador = dados_filtrados[
        dados_filtrados["INDICADOR"] == indicador
    ].sort_values("DATA")

    ultimo = dados_indicador.iloc[-1]

    coluna.metric(
        label=indicador,
        value=f"{ultimo['VALOR']:.4f}",
        delta=f"Data: {ultimo['DATA'].strftime('%d/%m/%Y')}"
    )

# GRAFICO HISTORICO
st.subheader("Historical Indicators")

if not dados_filtrados.empty:
    fig = px.line(
        dados_filtrados,
        x="DATA",
        y="VALOR",
        color="INDICADOR",
        markers=True,
        title="Economic Indicators Over Time"
    )

    fig.update_layout(
        hovermode="x unified",
        xaxis_title="Date",
        yaxis_title="Value",
        legend_title="Indicator"
    )

    st.plotly_chart(fig, use_container_width=True)

# TABELA DE DADOS
st.subheader("Indicator Data")

st.dataframe(
    dados_filtrados.sort_values("DATA", ascending=False),
    use_container_width=True
)

# RELATORIOS IA
st.divider()
st.subheader("AI Market Intelligence Reports")

st.dataframe(
    relatorios,
    use_container_width=True
)

st.caption("Data source: Central Bank of Brazil (BCB)")
st.caption("Developed with Python, Streamlit and Plotly.")
