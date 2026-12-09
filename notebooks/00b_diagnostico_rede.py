# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 00b Diagnóstico de rede para o BCB
# MAGIC **O que faz:** testa, só com endereços oficiais, se algum caminho do Banco Central (ou de fonte pública que republica as séries do BCB) é alcançável a partir do serverless.
# MAGIC **Por quê:** o teste 00 mostrou `NameResolutionError` para olinda.bcb.gov.br e api.bcb.gov.br. A doc da Free Edition diz que a saída para a internet é restrita a uma lista de domínios confiáveis, que não é publicada.
# MAGIC **Resultado esperado:** uma linha por endereço com resultado do DNS, status HTTP e tempo. Nenhum endereço é contornado: só testamos se o domínio está na lista liberada.

# COMMAND ----------

# DBTITLE 1,Configuração de rede do ambiente (proxy e DNS)
import os  # lê variáveis de ambiente
import socket  # resolve nomes (DNS) sem fazer requisição HTTP
proxies = {k: v for k, v in os.environ.items() if "proxy" in k.lower()}  # variáveis de proxy definidas pela plataforma, se houver
print("Variáveis de proxy:", proxies or "nenhuma")  # mostra se o tráfego passa por proxy
print("resolv.conf:", open("/etc/resolv.conf").read() if os.path.exists("/etc/resolv.conf") else "não encontrado")  # servidor DNS usado

# COMMAND ----------

# DBTITLE 1,Endereços oficiais que serão testados
ALVOS = [  # (nome, URL) só de órgãos oficiais
    ("bcb_olinda_https", "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/Moedas?$format=json"),  # OData PTAX
    ("bcb_olinda_http", "http://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/Moedas?$format=json"),  # mesmo endereço pela porta 80
    ("bcb_api_sgs", "https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados/ultimos/1?formato=json"),  # SGS, último valor
    ("bcb_www", "https://www.bcb.gov.br/"),  # site institucional
    ("bcb_www3", "https://www3.bcb.gov.br/"),  # serviços antigos do BCB
    ("bcb_dadosabertos", "https://dadosabertos.bcb.gov.br/api/3/action/package_list"),  # portal CKAN de dados abertos do BCB
    ("ipeadata_odata", "http://www.ipeadata.gov.br/api/odata4/Metadados('BM12_TJOVER12')"),  # Ipeadata (IPEA), republica séries do BCB
    ("ibge_sidra", "https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/63/p/last"),  # SIDRA (IPCA mensal), outro host do IBGE
    ("controle_open_meteo", "https://archive-api.open-meteo.com/v1/archive?latitude=-5.37&longitude=-49.12&start_date=2026-11-01&end_date=2026-11-01&hourly=temperature_2m"),  # controle que passou no teste 00
]

# COMMAND ----------

# DBTITLE 1,Resolver DNS e chamar cada endereço
import time  # mede o tempo
from urllib.parse import urlparse  # separa o host da URL
import requests  # cliente HTTP
linhas = []  # uma linha por alvo
for nome, url in ALVOS:  # percorre os alvos
    host = urlparse(url).hostname  # nome do servidor
    try:
        ips = sorted({i[4][0] for i in socket.getaddrinfo(host, 443)})  # IPs devolvidos pelo DNS
        dns = ",".join(ips)[:60]  # guarda os IPs encontrados
    except Exception as erro:  # DNS bloqueado ou nome inexistente
        dns = f"FALHA: {type(erro).__name__}"  # guarda o tipo da falha
    inicio = time.time()  # início da chamada HTTP
    try:
        r = requests.get(url, timeout=(10, 30))  # 10 s para conectar, 30 s para ler
        linhas.append((nome, host, dns, r.status_code, round(time.time() - inicio, 2), r.text[:120]))  # sucesso: status e começo da resposta
    except Exception as erro:  # falha de rede
        linhas.append((nome, host, dns, None, round(time.time() - inicio, 2), f"{type(erro).__name__}: {erro}"[-200:]))  # falha: final da mensagem com a causa
display(spark.createDataFrame(linhas, "alvo string, host string, dns string, status int, segundos double, resposta string"))  # tabela de resultado