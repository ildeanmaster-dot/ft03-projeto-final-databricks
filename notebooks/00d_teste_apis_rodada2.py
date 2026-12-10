# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 00d Teste de APIs candidatas (2ª rodada)
# MAGIC **O que faz:** testa, a partir do serverless, APIs públicas sem chave que atendem o enunciado (vários endpoints, JSON aninhado, paginação ou recorte por data).
# MAGIC **Por quê:** a Free Edition só libera uma lista de domínios confiáveis que não é publicada; o único jeito de saber é testar (OB-07 a OB-10).
# MAGIC **Resultado esperado:** uma linha por endpoint com DNS, status HTTP e começo da resposta. Uma API só é finalista se todos os endpoints dela derem 200.

# COMMAND ----------

# DBTITLE 1,Candidatas (API, endpoint, URL)
CANDIDATAS = [  # (api, endpoint, url) segunda rodada: provedores globais e hosts dos EUA
    ("world_bank", "indicador_mrv", "https://api.worldbank.org/v2/country/BR/indicator/SP.POP.TOTL?format=json&mrv=3"),  # reteste com recorte mínimo
    ("world_bank", "fontes", "https://api.worldbank.org/v2/sources?format=json&per_page=2"),  # catálogo de bases
    ("openalex", "works", "https://api.openalex.org/works?per-page=2&filter=publication_year:2026"),  # produção científica, cursor
    ("openalex", "institutions", "https://api.openalex.org/institutions?per-page=2&filter=country_code:BR"),  # instituições
    ("crossref", "works", "https://api.crossref.org/works?rows=2"),  # artigos (DOI)
    ("clinicaltrials", "studies", "https://clinicaltrials.gov/api/v2/studies?pageSize=2"),  # estudos clínicos, pageToken
    ("openfda", "eventos", "https://api.fda.gov/drug/event.json?limit=1"),  # eventos adversos de medicamentos
    ("nasa_eonet", "eventos", "https://eonet.gsfc.nasa.gov/api/v3/events?limit=2"),  # eventos naturais (queimadas, tempestades)
    ("nasa_eonet", "categorias", "https://eonet.gsfc.nasa.gov/api/v3/categories"),  # dimensão de categorias
    ("nasa_power", "diario", "https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M&community=AG&latitude=-5.37&longitude=-49.12&start=20261101&end=20261102&format=JSON"),  # clima NASA
    ("noaa_nws", "alertas", "https://api.weather.gov/alerts/active?limit=1"),  # alertas meteorológicos EUA
    ("usgs_water", "vazao", "https://waterservices.usgs.gov/nwis/iv/?format=json&sites=01646500&parameterCd=00060&period=PT2H"),  # vazão de rios
    ("usgs", "terremotos_count", "https://earthquake.usgs.gov/fdsnws/event/1/count?format=geojson&starttime=2026-11-01&endtime=2026-11-30&minmagnitude=4.5"),  # contagem para paginar
    ("socrata_nyc", "311", "https://data.cityofnewyork.us/resource/erm2-nwe9.json?$limit=2"),  # chamados 311 NYC, $limit/$offset
    ("socrata_chicago", "crimes", "https://data.cityofchicago.org/resource/ijzp-q8t2.json?$limit=2"),  # crimes Chicago
    ("socrata_cdc", "dados", "https://data.cdc.gov/resource/9mfq-cb36.json?$limit=2"),  # CDC
    ("bls", "cpi", "https://api.bls.gov/publicAPI/v1/timeseries/data/CUUR0000SA0"),  # inflação EUA
    ("sec_edgar", "empresa", "https://data.sec.gov/submissions/CIK0000320193.json"),  # empresa listada (Apple)
    ("imf", "indicadores", "https://www.imf.org/external/datamapper/api/v1/indicators"),  # FMI
    ("oecd", "sdmx", "https://sdmx.oecd.org/public/rest/dataflow/all?format=sdmx-json"),  # OCDE
    ("un_sdg", "metas", "https://unstats.un.org/sdgapi/v1/sdg/Goal/List"),  # ONU ODS
    ("wikimedia", "pageviews", "https://wikimedia.org/api/rest_v1/metrics/pageviews/top/pt.wikipedia/all-access/2026/11/01"),  # páginas mais vistas
    ("nominatim", "busca", "https://nominatim.openstreetmap.org/search?q=Maraba&format=json&limit=1"),  # geocodificação OSM
    ("citybikes", "redes", "https://api.citybik.es/v2/networks?fields=id,location"),  # bicicletas compartilhadas
    ("google_books", "volumes", "https://www.googleapis.com/books/v1/volumes?q=databricks&maxResults=2"),  # Google APIs públicas
    ("github_raw", "owid", "https://raw.githubusercontent.com/owid/co2-data/master/README.md"),  # Our World in Data via GitHub
    ("aws_open_data", "noaa_ghcn", "https://noaa-ghcn-pds.s3.amazonaws.com/?list-type=2&max-keys=2"),  # bucket público S3
    ("musicbrainz", "artistas", "https://musicbrainz.org/ws/2/artist?query=anitta&fmt=json&limit=1"),  # música
    ("tfl", "linhas", "https://api.tfl.gov.uk/Line/Mode/tube"),  # transporte de Londres
    ("nhtsa", "marcas", "https://vpic.nhtsa.dot.gov/api/vehicles/getallmakes?format=json"),  # veículos EUA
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
        r = requests.get(url, timeout=(10, 60), headers={"User-Agent": "ft03-teste-conectividade"})  # GET com identificação genérica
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