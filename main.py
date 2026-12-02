
import os
import sqlite3
import requests
import pandas as pd

from datetime import date, datetime
from google import genai


# CONFIGURAÇÕES
MODELO = "gemini-3.1-flash-lite"

INDICADORES = {
    "Selic": 432,
    "IPCA": 433,
    "Dolar": 1
}

LIMITES = {
    "Selic": 0.25,
    "IPCA": 0.30,
    "Dolar": 2.0
}


# 1. COLETA DOS DADOS DO BANCO CENTRAL
def coletar_indicador(codigo, nome):

    url = (
        f"https://api.bcb.gov.br/dados/serie/"
        f"bcdata.sgs.{codigo}/dados"
    )

    parametros = {
        "formato": "json",
        "dataInicial": "01/01/2020",
        "dataFinal": date.today().strftime("%d/%m/%Y")
    }

    resposta = requests.get(
        url,
        params=parametros,
        timeout=60
    )

    resposta.raise_for_status()

    df = pd.DataFrame(resposta.json())

    if df.empty:
        raise ValueError(f"Sem dados para {nome}")

    df["valor"] = pd.to_numeric(df["valor"])
    df["data"] = pd.to_datetime(
        df["data"],
        format="%d/%m/%Y"
    )

    df["indicador"] = nome

    return df


# 2. ARMAZENAMENTO SQLITE
def salvar_dados(conexao, df):

    registros = [
        (
            linha.data.strftime("%Y-%m-%d"),
            linha.indicador,
            float(linha.valor)
        )
        for linha in df.itertuples()
    ]

    conexao.executemany("""
        INSERT OR REPLACE INTO indicadores_economicos
        (data, indicador, valor)
        VALUES (?, ?, ?)
    """, registros)

    conexao.commit()


# 3. EXPORTAÇÃO DOS INDICADORES PARA POWER BI
def exportar_csv(conexao):

    df = pd.read_sql_query("""
        SELECT
            data,
            indicador,
            valor
        FROM indicadores_economicos
        ORDER BY data, indicador
    """, conexao)

    os.makedirs("data", exist_ok=True)

    df.to_csv(
        "data/indicadores.csv",
        index=False,
        encoding="utf-8"
    )

    print("CSV de indicadores exportado com sucesso!")
    print(f"{len(df)} registros exportados.")


# 4. PREPARAÇÃO DO BANCO
def preparar_banco(conexao):

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS indicadores_economicos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data DATE NOT NULL,
            indicador TEXT NOT NULL,
            valor REAL NOT NULL,
            UNIQUE(data, indicador)
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS relatorios_ia (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_referencia DATE NOT NULL,
            data_geracao TIMESTAMP NOT NULL,
            modelo_ia TEXT NOT NULL,
            prioridade TEXT,
            relatorio TEXT NOT NULL
        )
    """)

    conexao.commit()


# 5. MOTOR DE DECISÃO
def avaliar_variacoes(conexao):

    resultados = []

    for indicador, limite in LIMITES.items():

        dados = pd.read_sql_query("""
            SELECT data, valor
            FROM indicadores_economicos
            WHERE indicador = ?
            ORDER BY data DESC
            LIMIT 2
        """, conexao, params=(indicador,))

        if len(dados) < 2:
            continue

        atual = float(dados.iloc[0]["valor"])
        anterior = float(dados.iloc[1]["valor"])

        if indicador == "Dolar":
            variacao = ((atual - anterior) / anterior) * 100
        else:
            variacao = atual - anterior

        alerta = abs(variacao) >= limite

        resultados.append({
            "indicador": indicador,
            "data_atual": dados.iloc[0]["data"],
            "valor_atual": atual,
            "valor_anterior": anterior,
            "variacao": round(variacao, 4),
            "limite": limite,
            "alerta": alerta,
            "status": "ALERTA" if alerta else "NORMAL"
        })

    return pd.DataFrame(resultados)


# 6. CLASSIFICAÇÃO DE PRIORIDADE
def classificar_prioridade(resultado):

    alertas = resultado[resultado["alerta"] == True]

    quantidade = len(alertas)

    if quantidade == 0:
        prioridade = "BAIXA"

    elif any(
        abs(linha["variacao"]) >= linha["limite"] * 3
        for _, linha in alertas.iterrows()
    ):
        prioridade = "CRÍTICA"

    elif any(
        abs(linha["variacao"]) >= linha["limite"] * 2
        for _, linha in alertas.iterrows()
    ):
        prioridade = "ALTA"

    else:
        prioridade = "MÉDIA"

    return {
        "prioridade": prioridade,
        "quantidade_alertas": quantidade
    }


# 7. ANÁLISE COM GEMINI
def gerar_relatorio(resultado, prioridade):

    chave = os.environ.get("GEMINI_API_KEY", "")

    print("GEMINI_API_KEY encontrada:", bool(chave))
    print("Tamanho da chave:", len(chave))

    if not chave:
        raise ValueError(
            "A chave Gemini não foi recebida pelo GitHub Actions."
        )

    client = genai.Client(api_key=chave)

    prompt = f"""
    Você é um agente profissional de inteligência econômica.

    Analise os dados abaixo:

    Indicadores:
    {resultado.to_dict(orient="records")}

    Prioridade calculada pelo Python:
    {prioridade}

    Produza um relatório executivo contendo:

    1. Resumo executivo.
    2. Indicadores em alerta.
    3. Indicadores normais.
    4. Interpretação econômica.
    5. Limitações da análise.

    REGRAS:
    - Não invente valores, datas ou acontecimentos.
    - Não invente causas econômicas.
    - Diferencie fatos de hipóteses.
    - Não altere a prioridade calculada pelo Python.
    - Considere as diferentes frequências dos indicadores.
    - Seja objetivo e profissional.
    """

    resposta = client.models.generate_content(
        model=MODELO,
        contents=prompt
    )

    if not resposta.text:
        raise ValueError("Gemini não retornou um relatório.")

    return resposta.text


# 8. SALVAMENTO DO RELATÓRIO DA IA
def salvar_relatorio(conexao, relatorio, prioridade):

    conexao.execute("""
        INSERT INTO relatorios_ia (
            data_referencia,
            data_geracao,
            modelo_ia,
            prioridade,
            relatorio
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        date.today().isoformat(),
        datetime.now().isoformat(timespec="seconds"),
        MODELO,
        prioridade["prioridade"],
        relatorio
    ))

    conexao.commit()

    print("Relatório da IA salvo no SQLite!")


# 9. EXPORTAÇÃO DOS RELATÓRIOS PARA POWER BI
def exportar_relatorios_csv(conexao):

    df = pd.read_sql_query("""
        SELECT
            id,
            data_referencia,
            data_geracao,
            modelo_ia,
            prioridade,
            relatorio
        FROM relatorios_ia
        ORDER BY data_geracao DESC
    """, conexao)

    os.makedirs("data", exist_ok=True)

    df.to_csv(
        "data/relatorios_ia.csv",
        index=False,
        encoding="utf-8"
    )

    print("CSV de relatórios da IA exportado com sucesso!")
    print(f"{len(df)} relatórios exportados.")


# 10. ENVIO DO TELEGRAM
def enviar_telegram(relatorio, prioridade):

    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]

    mensagem = (
        "🤖 MARKET INTELLIGENCE AGENT\n\n"
        f"🚨 PRIORIDADE: {prioridade['prioridade']}\n"
        f"Quantidade de alertas: "
        f"{prioridade['quantidade_alertas']}\n\n"
        "RELATÓRIO EXECUTIVO\n"
        "----------------------\n"
        f"{relatorio}"
    )

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    resposta = requests.post(
        url,
        data={
            "chat_id": chat_id,
            "text": mensagem
        },
        timeout=30
    )

    resposta.raise_for_status()

    if not resposta.json().get("ok"):
        raise RuntimeError("Falha no envio do Telegram.")

    print("Relatório enviado ao Telegram!")


# 11. EXECUÇÃO PRINCIPAL
def main():

    print("Iniciando Market Intelligence Agent...")

    conexao = sqlite3.connect("market_intelligence.db")

    try:

        preparar_banco(conexao)

        for nome, codigo in INDICADORES.items():

            print(f"Coletando {nome}...")

            df = coletar_indicador(codigo, nome)

            salvar_dados(conexao, df)

            print(f"{len(df)} registros coletados.")

        # Exportar indicadores para Power BI
        exportar_csv(conexao)

        resultado = avaliar_variacoes(conexao)

        if resultado.empty:
            raise ValueError(
                "Não foi possível avaliar os indicadores."
            )

        prioridade = classificar_prioridade(resultado)

        print("Prioridade:", prioridade["prioridade"])

        # Gerar relatório com Gemini
        relatorio = gerar_relatorio(resultado, prioridade)

        # Salvar relatório no banco
        salvar_relatorio(
            conexao,
            relatorio,
            prioridade
        )

        # Exportar histórico de relatórios para Power BI
        exportar_relatorios_csv(conexao)

        # Enviar relatório pelo Telegram
        enviar_telegram(relatorio, prioridade)

        print("Execução concluída com sucesso!")

    finally:
        conexao.close()


if __name__ == "__main__":
    main()
