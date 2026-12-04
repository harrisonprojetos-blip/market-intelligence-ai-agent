
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Market Intelligence Dashboard",
    page_icon="📊",
    layout="wide"
)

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

@st.cache_data(ttl=300)
def carregar_dados():
    indicadores = pd.read_csv(URL_INDICADORES)
    relatorios = pd.read_csv(URL_RELATORIOS)

    indicadores.columns = indicadores.columns.str.strip().str.lower()
    relatorios.columns = relatorios.columns.str.strip().str.lower()

    return indicadores, relatorios

try:
    df, relatorios = carregar_dados()
except Exception as erro:
    st.error(f"Erro ao carregar os dados: {erro}")
    st.stop()

# VALIDAR COLUNAS
colunas_necessarias = {"data", "valor", "indicador"}

if not colunas_necessarias.issubset(df.columns):
    st.error(f"Colunas encontradas: {list(df.columns)}")
    st.stop()

# TRATAMENTO
df["data"] = pd.to_datetime(df["data"], errors="coerce")
df["valor"] = pd.to_numeric(df["valor"], errors="coerce")

df = df.dropna(subset=["data", "valor"])
df = df.sort_values("data")

# CABECALHO
st.title("📊 Market Intelligence Dashboard")
st.caption(
    "Economic indicators monitoring powered by Python and Generative AI"
)

st.divider()

# FILTROS
st.sidebar.header("Dashboard Filters")

indicadores_disponiveis = sorted(
    df["indicador"].dropna().unique()
)

selecionados = st.sidebar.multiselect(
    "Selecione os indicadores",
    indicadores_disponiveis,
    default=indicadores_disponiveis
)

if not selecionados:
    st.warning("Selecione pelo menos um indicador.")
    st.stop()

dados_filtrados = df[
    df["indicador"].isin(selecionados)
].copy()

# KPIS
st.subheader("Economic Overview")

colunas = st.columns(len(selecionados))

for coluna, indicador in zip(colunas, selecionados):
    historico = dados_filtrados[
        dados_filtrados["indicador"] == indicador
    ].sort_values("data")

    ultimo = historico.iloc[-1]

    coluna.metric(
        label=indicador,
        value=f"{ultimo['valor']:.4f}",
        delta=ultimo["data"].strftime("%d/%m/%Y")
    )

# GRAFICO
st.divider()
st.subheader("Historical Indicators")

fig = px.line(
    dados_filtrados,
    x="data",
    y="valor",
    color="indicador",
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

# TABELA
st.subheader("Indicator Data")

st.dataframe(
    dados_filtrados.sort_values("data", ascending=False),
    use_container_width=True,
    hide_index=True
)

# RELATORIOS IA
st.divider()
st.subheader("AI Market Intelligence Reports")

if not relatorios.empty:
    if "data_geracao" in relatorios.columns:
        relatorios["data_geracao"] = pd.to_datetime(
            relatorios["data_geracao"], errors="coerce"
        )
        relatorios = relatorios.sort_values(
            "data_geracao", ascending=False
        )

    for _, relatorio in relatorios.iterrows():
        data = relatorio.get("data_geracao", "Data indisponível")
        prioridade = relatorio.get("prioridade", "Não informada")
        texto = relatorio.get("relatorio", "Relatório indisponível")

        if pd.notna(data) and isinstance(data, pd.Timestamp):
            data = data.strftime("%d/%m/%Y %H:%M")

        with st.expander(
            f"Relatório: {data} | Prioridade: {prioridade}"
        ):
            st.markdown(str(texto))
else:
    st.info("Nenhum relatório de IA disponível.")

st.divider()
st.caption("Data source: Central Bank of Brazil (BCB)")
st.caption("Developed with Python, Streamlit and Plotly.")
