# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 00c Teste de APIs candidatas
# MAGIC **O que faz:** testa, a partir do serverless, APIs públicas sem chave que atendem o enunciado (vários endpoints, JSON aninhado, paginação ou recorte por data).
# MAGIC **Por quê:** a Free Edition só libera uma lista de domínios confiáveis que não é publicada; o único jeito de saber é testar (OB-07 a OB-10).
# MAGIC **Resultado esperado:** uma linha por endpoint com DNS, status HTTP e começo da resposta. Uma API só é finalista se todos os endpoints dela derem 200.

# COMMAND ----------

# DBTITLE 1,Candidatas (API, endpoint, URL)
CANDIDATAS = [  # (api, endpoint, url) com o menor recorte possível
    ("camara_deputados", "deputados", "https://dadosabertos.camara.leg.br/api/v2/deputados?itens=2&pagina=1"),  # cadastro paginado
    ("camara_deputados", "despesas", "https://dadosabertos.camara.leg.br/api/v2/deputados/204554/despesas?ano=2026&itens=2"),  # fato por deputado
    ("senado", "senadores", "https://legis.senado.leg.br/dadosabertos/senador/lista/atual.json"),  # cadastro do Senado
    ("world_bank", "paises", "https://api.worldbank.org/v2/country?format=json&per_page=2"),  # dimensão paginada
    ("world_bank", "indicador", "https://api.worldbank.org/v2/country/BR/indicator/NY.GDP.MKTP.CD?format=json&date=2020:2024&per_page=5"),  # série por país
    ("frankfurter", "moedas", "https://api.frankfurter.dev/v1/currencies"),  # dimensão de moedas (BCE)
    ("frankfurter", "serie", "https://api.frankfurter.dev/v1/2026-11-01..2026-11-05?base=USD&symbols=BRL,EUR"),  # câmbio por período
    ("open_meteo", "geocoding", "https://geocoding-api.open-meteo.com/v1/search?name=Maraba&count=1"),  # cidades
    ("open_meteo", "archive", "https://archive-api.open-meteo.com/v1/archive?latitude=-5.37&longitude=-49.12&start_date=2026-11-01&end_date=2026-11-01&hourly=temperature_2m"),  # histórico
    ("usgs", "terremotos", "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&starttime=2026-11-01&endtime=2026-11-02&minmagnitude=5"),  # eventos por período
    ("jolpica_f1", "corridas", "https://api.jolpi.ca/ergast/f1/2025/races.json?limit=2"),  # Fórmula 1: calendário
    ("jolpica_f1", "resultados", "https://api.jolpi.ca/ergast/f1/2025/1/results.json?limit=2"),  # resultados por corrida
    ("rest_countries", "paises", "https://restcountries.com/v3.1/region/americas?fields=name,cca3,population"),  # países
    ("coingecko", "moedas", "https://api.coingecko.com/api/v3/coins/markets?vs_currency=brl&per_page=2&page=1"),  # mercado cripto
    ("github", "repos", "https://api.github.com/repos/apache/spark/releases?per_page=2"),  # releases (60 chamadas/h sem token)
    ("eurostat", "dados", "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_manr?format=JSON&geo=DE&coicop=CP00&sinceTimePeriod=2026-01"),  # inflação UE
    ("nager_date", "feriados", "https://date.nager.at/api/v3/PublicHolidays/2026/BR"),  # feriados
    ("pokeapi", "lista", "https://pokeapi.co/api/v2/pokemon?limit=2"),  # controle de API didática paginada
    ("hacker_news", "top", "https://hacker-news.firebaseio.com/v0/topstories.json"),  # controle
    ("huggingface", "datasets", "https://huggingface.co/api/datasets?limit=2"),  # controle de domínio de ML
]

# COMMAND ----------

# DBTITLE 1,Resolver DNS e chamar cada endpoint
import socket  # resolução de nome sem HTTP
import time  # tempo de cada chamada
from urllib.parse import urlparse  # extrai o host
import requests  # cliente HTTP
linhas = []  # resultado
for api, endpoint, url in CANDIDATAS:  # percorre as candidatas
    host = urlparse(url).hostname  # servidor
    try:
        socket.getaddrinfo(host, 443)  # DNS
        dns = "ok"  # nome resolvido
    except Exception as erro:
        dns = f"FALHA {type(erro).__name__}"  # bloqueado no DNS
    inicio = time.time()  # mede a chamada
    try:
        r = requests.get(url, timeout=(10, 30), headers={"User-Agent": "ft03-teste-conectividade"})  # GET com identificação genérica
        linhas.append((api, endpoint, host, dns, r.status_code, round(time.time() - inicio, 2), r.text[:100]))  # sucesso
    except Exception as erro:
        linhas.append((api, endpoint, host, dns, None, round(time.time() - inicio, 2), f"{type(erro).__name__}"))  # falha
df = spark.createDataFrame(linhas, "api string, endpoint string, host string, dns string, status int, segundos double, resposta string")  # tabela
display(df)  # detalhe por endpoint

# COMMAND ----------

# DBTITLE 1,Resumo: APIs com todos os endpoints em 200
from pyspark.sql import functions as F  # funções do Spark
display(df.groupBy("api").agg(F.count("*").alias("endpoints"), F.sum(F.when(F.col("status") == 200, 1).otherwise(0)).alias("ok"))
          .withColumn("finalista", F.col("endpoints") == F.col("ok")).orderBy(F.desc("finalista"), "api"))  # finalistas primeiro