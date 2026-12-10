# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 00e Descoberta do formato real das APIs do Radar de eventos naturais
# MAGIC **O que faz:** chama uma vez cada endpoint que o projeto vai usar (NASA EONET, NASA POWER, World Bank e o arquivo de fronteiras de países) e mostra as chaves que vieram na resposta.
# MAGIC **Por quê:** a documentação oficial não lista todos os nomes de campos; o que estiver marcado "A validar" nas skills e na pasta docs/03-fontes só vira fato com o retorno real.
# MAGIC **Resultado esperado:** uma linha por chamada com status 200, tempo e a lista de chaves de cada nível. Não grava nada: só leitura.

# COMMAND ----------

# DBTITLE 1,Chamadas de descoberta (fonte, o que mostra, URL)
CHAMADAS = [  # (fonte, descricao, url) uma chamada pequena por endpoint
    ("eonet", "eventos_janela", "https://eonet.gsfc.nasa.gov/api/v3/events?status=all&start=2026-11-01&end=2026-11-07&limit=5"),  # eventos abertos e fechados numa semana
    ("eonet", "eventos_abertos", "https://eonet.gsfc.nasa.gov/api/v3/events?status=open&limit=5"),  # eventos ainda abertos
    ("eonet", "categorias", "https://eonet.gsfc.nasa.gov/api/v3/categories"),  # dimensão de categorias
    ("eonet", "fontes", "https://eonet.gsfc.nasa.gov/api/v3/sources"),  # dimensão de fontes
    ("eonet", "magnitudes", "https://eonet.gsfc.nasa.gov/api/v3/magnitudes"),  # unidades de magnitude
    ("power", "diario_ponto", "https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,T2M_MAX,T2M_MIN,PRECTOTCORR,WS10M,RH2M&community=AG&latitude=-5.37&longitude=-49.12&start=20261101&end=20261107&format=JSON"),  # 6 parâmetros de clima em 7 dias
    ("world_bank", "paises", "https://api.worldbank.org/v2/country?format=json&per_page=400"),  # países e agregados regionais
    ("world_bank", "populacao_todos", "https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?format=json&date=2023&per_page=400"),  # população de todos os países em 2023
    ("world_bank", "pib_per_capita_br", "https://api.worldbank.org/v2/country/BR/indicator/NY.GDP.PCAP.CD?format=json&mrv=3"),  # PIB per capita do Brasil, 3 últimos
    ("fronteiras", "natural_earth_paises", "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson"),  # polígonos de países
]

# COMMAND ----------

# DBTITLE 1,Funções para descrever a estrutura do JSON
def chaves(obj):  # devolve as chaves de um dicionário, ou o tipo se não for dicionário
    return ",".join(sorted(obj.keys())) if isinstance(obj, dict) else type(obj).__name__  # lista ordenada de chaves

def primeiro(lista):  # primeiro item de uma lista, ou None
    return lista[0] if isinstance(lista, list) and lista else None  # evita erro em lista vazia

def descrever(fonte, descricao, js):  # monta até 4 níveis de chaves conforme a fonte
    n1 = chaves(js)  # nível 1: raiz
    n2 = n3 = n4 = ""  # níveis internos
    if fonte == "eonet" and isinstance(js, dict):  # EONET: lista dentro da raiz
        lista = js.get("events") or js.get("categories") or js.get("sources") or js.get("magnitudes") or []  # pega a lista que vier
        item = primeiro(lista)  # primeiro registro
        n2 = f"{len(lista)} itens; item: {chaves(item)}"  # chaves do registro
        if isinstance(item, dict):  # campos aninhados do evento
            n3 = "categories[0]: " + chaves(primeiro(item.get("categories"))) + " | sources[0]: " + chaves(primeiro(item.get("sources")))  # listas internas
            n4 = "geometry[0]: " + chaves(primeiro(item.get("geometry")))  # geometria com data e magnitude
    elif fonte == "power" and isinstance(js, dict):  # POWER: Feature GeoJSON
        props = js.get("properties", {})  # propriedades
        n2 = "properties: " + chaves(props)  # blocos internos
        param = props.get("parameter", {})  # valores por parâmetro
        n3 = "parameter: " + chaves(param)  # nomes dos parâmetros aceitos
        um = next(iter(param.values()), {})  # série do primeiro parâmetro
        n4 = "valores: " + str(list(um.items())[:3]) + " | header: " + str(js.get("header", {}))[:300] + " | messages: " + str(js.get("messages"))[:200]  # datas, cabeçalho e mensagens
    elif fonte == "world_bank" and isinstance(js, list):  # World Bank: [cabeçalho, registros]
        n2 = "cabecalho: " + str(js[0])  # page, pages, per_page, total
        item = primeiro(js[1]) if len(js) > 1 else None  # primeiro registro
        n3 = "registro: " + chaves(item)  # campos de cada linha
        n4 = str(item)[:300]  # exemplo real
    elif fonte == "fronteiras" and isinstance(js, dict):  # GeoJSON de países
        f0 = primeiro(js.get("features"))  # primeiro país
        n2 = f"{len(js.get('features', []))} features"  # quantidade de países
        n3 = "properties: " + (chaves(f0.get("properties")) if f0 else "")[:1500]  # colunas disponíveis
        n4 = "geometry.type: " + str(f0.get("geometry", {}).get("type") if f0 else None)  # Polygon ou MultiPolygon
    return n1, n2, n3, n4  # quatro níveis

# COMMAND ----------

# DBTITLE 1,Executar as chamadas e mostrar a estrutura
import time  # mede o tempo de cada chamada
import requests  # cliente HTTP
linhas = []  # resultado
for fonte, descricao, url in CHAMADAS:  # uma chamada por endpoint
    inicio = time.time()  # início
    try:
        r = requests.get(url, timeout=(10, 60), headers={"User-Agent": "ft03-projeto-final-estudo"})  # GET com identificação genérica
        segundos = round(time.time() - inicio, 2)  # duração
        try:
            n1, n2, n3, n4 = descrever(fonte, descricao, r.json())  # estrutura do JSON
        except ValueError:
            n1, n2, n3, n4 = "nao_json", r.text[:200], "", ""  # resposta que não é JSON
        linhas.append((fonte, descricao, r.status_code, segundos, len(r.content), n1, n2, n3, n4))  # sucesso
    except Exception as erro:
        linhas.append((fonte, descricao, None, round(time.time() - inicio, 2), 0, type(erro).__name__, str(erro)[:200], "", ""))  # falha de rede
df = spark.createDataFrame(linhas, "fonte string, descricao string, status int, segundos double, bytes long, nivel1 string, nivel2 string, nivel3 string, nivel4 string")  # tabela
display(df)  # uma linha por chamada

# COMMAND ----------

# DBTITLE 1,Funções espaciais no serverless (st_point e st_contains)
# MAGIC %sql
# MAGIC -- Confere se o serverless da Free Edition aceita as funções ST (doc: Databricks Runtime 17.1 ou superior)
# MAGIC SELECT st_contains(                                          -- o polígono contém o ponto?
# MAGIC          st_geomfromgeojson('{"type":"Polygon","coordinates":[[[0,0],[10,0],[10,10],[0,10],[0,0]]]}'),  -- quadrado de teste
# MAGIC          st_point(5, 5, 4326)                                -- ponto no meio (longitude, latitude, SRID)
# MAGIC        ) AS esperado_true