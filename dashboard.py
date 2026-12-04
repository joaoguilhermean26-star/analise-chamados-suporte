import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Análise de Chamados de Suporte",
    layout="wide"
)

df = pd.read_csv("dados/chamados.csv")

st.title("Dashboard - Chamados de Suporte")
st.write("Avaliação Integradora II - Ciências de Dados")

# Indicadores
st.header("Indicadores gerais")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total de chamados", len(df))
col2.metric("Tempo médio", f'{df["tempo"].mean():.2f} min')
col3.metric("Alta prioridade", f'{(df["prioridade"] == "Alta").mean() * 100:.2f}%')
col4.metric("Chamados reabertos", f'{(df["reaberturas"] > 0).mean() * 100:.2f}%')

# Distribuição dos chamados
st.header("Distribuição dos chamados")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Chamados por categoria")

    categorias = df["categoria"].value_counts().to_frame("Quantidade")
    categorias["Proporção (%)"] = categorias["Quantidade"] / len(df) * 100

    st.dataframe(categorias.round(2))
    st.bar_chart(categorias["Quantidade"])

with col2:
    st.subheader("Chamados por prioridade")

    prioridades = df["prioridade"].value_counts().to_frame("Quantidade")
    prioridades["Proporção (%)"] = prioridades["Quantidade"] / len(df) * 100

    st.dataframe(prioridades.round(2))
    st.bar_chart(prioridades["Quantidade"])

# Estatística descritiva
st.header("Estatística descritiva")

tempo = df["tempo"]

estatisticas = pd.DataFrame({
    "Medida": [
        "Média",
        "Mediana",
        "Mínimo",
        "Máximo",
        "Amplitude",
        "Variância amostral",
        "Desvio-padrão amostral"
    ],
    "Valor": [
        tempo.mean(),
        tempo.median(),
        tempo.min(),
        tempo.max(),
        tempo.max() - tempo.min(),
        tempo.var(),
        tempo.std()
    ]
})

st.dataframe(estatisticas.round(2))

# Proporções específicas
st.header("Proporções de chamados")

proporcoes = pd.DataFrame({
    "Indicador": [
        "Alta prioridade",
        "Chamados reabertos",
        "Acima de 120 minutos"
    ],
    "Quantidade": [
        (df["prioridade"] == "Alta").sum(),
        (df["reaberturas"] > 0).sum(),
        (df["tempo"] > 120).sum()
    ]
})

proporcoes["Proporção (%)"] = proporcoes["Quantidade"] / len(df) * 100

st.dataframe(proporcoes.round(2))
st.caption("120 minutos é um limite de referência, não um SLA oficial.")

# Gráfico de linhas
st.header("Evolução dos chamados")

if "data_abertura" in df.columns:
    datas = pd.to_datetime(df["data_abertura"], errors="coerce")
    chamados_periodo = datas.dt.normalize().value_counts().sort_index()
    st.line_chart(chamados_periodo)
else:
    st.warning("A base não possui datas de abertura dos chamados.")

# Histograma e boxplot
st.header("Distribuição do tempo de atendimento")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Histograma")

    fig, ax = plt.subplots()

    ax.hist(
        df["tempo"],
        bins=[0, 60, 120, 180, 240, 300],
        color="steelblue",
        edgecolor="black"
    )

    ax.set_xlabel("Tempo de atendimento (min)")
    ax.set_ylabel("Quantidade de chamados")

    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.subheader("Boxplot por prioridade")

    fig, ax = plt.subplots()

    ax.boxplot([
        df[df["prioridade"] == "Baixa"]["tempo"],
        df[df["prioridade"] == "Média"]["tempo"],
        df[df["prioridade"] == "Alta"]["tempo"]
    ], tick_labels=["Baixa", "Média", "Alta"])

    ax.set_xlabel("Prioridade")
    ax.set_ylabel("Tempo de atendimento (min)")

    st.pyplot(fig)
    plt.close(fig)

# Gráficos de dispersão
st.header("Gráficos de dispersão")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Interações x Tempo")

    fig, ax = plt.subplots()

    ax.scatter(df["interacoes"], df["tempo"])
    ax.set_xlabel("Número de interações")
    ax.set_ylabel("Tempo de atendimento (min)")
    ax.grid(alpha=0.3)

    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.subheader("Reaberturas x Satisfação")

    fig, ax = plt.subplots()

    ax.scatter(df["reaberturas"], df["satisfacao"])
    ax.set_xlabel("Número de reaberturas")
    ax.set_ylabel("Nível de satisfação")
    ax.set_xticks([0, 1, 2, 3])
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.grid(alpha=0.3)

    st.pyplot(fig)
    plt.close(fig)

# Correlação
st.header("Análise de correlação")

correlacoes = df[
    ["interacoes", "reaberturas", "tempo", "satisfacao"]
].corr(method="pearson")

st.dataframe(correlacoes.round(3))

st.caption(
    "A satisfação é uma variável ordinal, cuja pontuação "
    "foi utilizada nesta análise exploratória."
)

# Valores atípicos
st.header("Valores atípicos")

q1 = tempo.quantile(0.25)
q3 = tempo.quantile(0.75)
iqr = q3 - q1

outliers = df[
    (tempo < q1 - 1.5 * iqr) |
    (tempo > q3 + 1.5 * iqr)
]

st.metric("Valores atípicos identificados", len(outliers))

# Padrões identificados
st.header("Padrões identificados")

st.markdown("""
- Chamados de alta prioridade apresentam maiores tempos de atendimento.
- Chamados com mais interações tendem a apresentar maior duração.
- Chamados com mais reaberturas tendem a apresentar menor satisfação.
- Não foram identificados valores atípicos no tempo de atendimento pelo método IQR.
""")

# Conclusão
st.header("Conclusão")

st.write("""
Os resultados indicam associações entre o número de interações,
as reaberturas, o tempo de atendimento e a satisfação dos usuários.

As conclusões estão limitadas aos 15 registros analisados.
As correlações identificadas não estabelecem relações de causa e efeito.
""")

# Propostas de melhorias
st.header("Propostas de melhorias")

st.markdown("""
- Criação de novos indicadores de desempenho.
- Alertas para chamados críticos.
- Disponibilização de filtros.
- Utilização de dashboards gerenciais.
- Classificação automática de chamados.
- Criação de indicadores de SLA.
""")