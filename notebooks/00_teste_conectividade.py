# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 00 Teste de conectividade
# MAGIC **O que faz:** chama cada domínio da API do Banco Central uma vez, a partir do serverless.
# MAGIC **Por quê:** o enunciado avisa que o serverless restringe portas e protocolos; sem rede não há ingestão.
# MAGIC **Resultado esperado:** uma linha por endpoint com status HTTP, tempo e tamanho. Status 200 em todos = rede liberada.

# COMMAND ----------

# DBTITLE 1,Endpoints que serão testados
import time  # mede o tempo de cada chamada
import requests  # cliente HTTP usado em todo o projeto

OLINDA = "https://olinda.bcb.gov.br/olinda/servico"  # base das APIs OData do BCB
ENDPOINTS = {  # nome legível -> URL com o menor recorte possível
    "ptax_moedas": f"{OLINDA}/PTAX/versao/v1/odata/Moedas?$format=json",  # dimensão de moedas
    "ptax_cotacao": f"{OLINDA}/PTAX/versao/v1/odata/CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)?@moeda='USD'&@dataInicial='12-01-2026'&@dataFinalCotacao='12-05-2026'&$format=json",  # cotações do dólar em 5 dias
    "focus_anuais": f"{OLINDA}/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais?$top=5&$format=json",  # 5 linhas do Focus
    "sgs_selic": "https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados?formato=json&dataInicial=01/11/2026&dataFinal=30/11/2026",  # série SGS 432 em novembro
    "brasilapi_taxas": "https://brasilapi.com.br/api/taxas/v1",  # BrasilAPI (alternativa)
    "ibge_estados": "https://servicodados.ibge.gov.br/api/v1/localidades/estados",  # IBGE Localidades (alternativa)
    "open_meteo": "https://archive-api.open-meteo.com/v1/archive?latitude=-5.37&longitude=-49.12&start_date=2026-11-01&end_date=2026-11-01&hourly=temperature_2m",  # Open-Meteo (alternativa)
    "controle_pypi": "https://pypi.org/simple/requests/",  # controle: domínio que costuma ser liberado
    "om_geocoding": "https://geocoding-api.open-meteo.com/v1/search?name=Maraba&count=1&language=pt&countryCode=BR",  # Open-Meteo: cadastro de cidades
    "om_forecast": "https://api.open-meteo.com/v1/forecast?latitude=-5.37&longitude=-49.12&daily=temperature_2m_max&forecast_days=1",  # Open-Meteo: previsão
    "om_air_quality": "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=-5.37&longitude=-49.12&hourly=pm10&forecast_days=1",  # Open-Meteo: qualidade do ar
    "om_flood": "https://flood-api.open-meteo.com/v1/flood?latitude=-5.37&longitude=-49.12&daily=river_discharge&forecast_days=1",  # Open-Meteo: vazão de rios
}

# COMMAND ----------

# DBTITLE 1,Chamar cada endpoint e mostrar o resultado
resultados = []  # uma linha por endpoint
for nome, url in ENDPOINTS.items():  # percorre os endpoints na ordem acima
    inicio = time.time()  # marca o início da chamada
    try:
        r = requests.get(url, timeout=(10, 30))  # 10 s para conectar, 30 s para ler
        resultados.append((nome, r.status_code, round(time.time() - inicio, 2), len(r.content), r.text[:150]))  # guarda status, segundos, bytes e o começo da resposta
    except Exception as erro:  # rede bloqueada cai aqui (DNS, conexão recusada, timeout)
        resultados.append((nome, None, round(time.time() - inicio, 2), 0, f"{type(erro).__name__}: {erro}"[-300:]))  # guarda o final da mensagem, onde aparece a causa (DNS, proxy, conexão recusada)
display(spark.createDataFrame(resultados, "endpoint string, status int, segundos double, bytes long, inicio_resposta string"))  # mostra a tabela no notebook