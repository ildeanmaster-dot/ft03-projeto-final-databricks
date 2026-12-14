# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 02 Bronze: Landing para Delta com metadados de auditoria
# MAGIC **O que faz:** lê os JSON da Landing que ainda não estão na Bronze e grava em `bronze.<entidade>` (append), com a estrutura original e colunas de auditoria.
# MAGIC **Por quê:** a Bronze guarda o dado como chegou, em Delta, e diz de qual arquivo e lote veio cada linha (ADR-003). Tipagem e desaninhamento ficam para a Silver.
# MAGIC **Resultado esperado:** uma tabela por entidade; rodar de novo sem lote novo grava 0 linhas.
# MAGIC
# MAGIC | Entidade | Como lê | Linha da Bronze |
# MAGIC |---|---|---|
# MAGIC | eonet_categorias, eonet_fontes, eonet_eventos, power_clima_diario, referencia_paises | `spark.read.json` (um objeto JSON por arquivo; eventos com schema explícito, `coordinates` em texto) | 1 por arquivo, com as listas aninhadas intactas |
# MAGIC | wb_paises, wb_indicadores | texto inteiro + `from_json` com schema explícito (a resposta é `[cabeçalho, [registros]]`, tipos diferentes no mesmo array) | 1 por página, com `cabecalho` e `registros` |
# MAGIC
# MAGIC Com o widget `fonte` = `todas` (padrão), processa todas as entidades que tiverem arquivo novo.

# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
dbutils.widgets.dropdown("fonte", "todas", ["todas", "eonet", "world_bank", "referencia", "power"])  # o Job passa uma fonte; à mão, todas
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
FONTE = globals().get("FONTE_ESCOLHIDA") or dbutils.widgets.get("fonte")  # mesmo padrão do 01 (OB-22)
ENTIDADES = {  # entidades de cada fonte
    "eonet": ["eonet_categorias", "eonet_fontes", "eonet_eventos"],
    "world_bank": ["wb_paises", "wb_indicadores"],
    "referencia": ["referencia_paises"],
    "power": ["power_clima_diario"],
}
ALVO = [e for f, lista in ENTIDADES.items() if FONTE in ("todas", f) for e in lista]  # entidades desta execução
print(CATALOGO, FONTE, ALVO)  # conferência

# COMMAND ----------

# DBTITLE 1,Schemas explícitos do World Bank e dos eventos do EONET (campos confirmados no 00e)
CAB_WB = "page INT, pages INT, per_page INT, total INT, sourceid STRING, lastupdated STRING"  # cabeçalho (per_page às vezes vem como texto; o cast resolve)
ID_VALOR = "struct<id: string, iso2code: string, value: string>"  # região, renda, tipo de empréstimo
REG_PAISES = (f"array<struct<id: string, iso2Code: string, name: string, region: {ID_VALOR}, adminregion: {ID_VALOR}, "
              f"incomeLevel: {ID_VALOR}, lendingType: {ID_VALOR}, capitalCity: string, longitude: string, latitude: string>>")  # /country
ESQ_EONET_EVENTOS = ("title string, description string, link string, events array<struct<id: string, title: string, description: string, "
                     "link: string, closed: string, categories: array<struct<id: string, title: string>>, "
                     "sources: array<struct<id: string, url: string>>, geometry: array<struct<magnitudeValue: double, "
                     "magnitudeUnit: string, date: string, type: string, coordinates: string>>>>")  # coordinates em texto: Point e Polygon têm formatos diferentes (OB-25)
ESQ_POWER = ("type string, geometry struct<type: string, coordinates: array<double>>, "
             "properties struct<parameter: map<string, map<string, double>>>, header struct<fill_value: double, time_standard: string>, "
             "messages array<string>, parameters map<string, struct<units: string, longname: string>>")  # datas viram chaves de mapa, não colunas
REG_INDICADORES = ("array<struct<indicator: struct<id: string, value: string>, country: struct<id: string, value: string>, "
                   "countryiso3code: string, date: string, value: double, unit: string, obs_status: string, decimal: int>>")  # /indicator

# COMMAND ----------

# DBTITLE 1,Funções de leitura
from pyspark.sql import functions as F  # funções do Spark
PADRAO_LOTE = r"_(\d{8}T\d{6}Z)_"  # o lote está no nome do arquivo: <entidade>_<lote>_<parte>.json

def arquivos_novos(entidade):  # arquivos registrados na ingestão que a Bronze ainda não leu
    tabela = f"{CATALOGO}.bronze.{entidade}"  # destino
    ja_lidos = (f"AND NOT EXISTS (SELECT 1 FROM {tabela} b WHERE b._arquivo_nome = element_at(split(a.arquivo, '/'), -1))"
                if spark.catalog.tableExists(tabela) else "")  # compara pelo nome do arquivo, que é único
    return [r.arquivo for r in spark.sql(f"SELECT arquivo FROM {CATALOGO}.controle.arquivos a WHERE entidade = :entidade {ja_lidos}", args={"entidade": entidade}).collect()]  # valor por marcador (MLH-12)

def com_auditoria(df):  # colunas de auditoria comuns a todas as tabelas
    caminho = F.col("_metadata.file_path")  # caminho do arquivo lido
    return (df.withColumn("_arquivo_origem", caminho)  # caminho completo
              .withColumn("_arquivo_nome", F.element_at(F.split(caminho, "/"), -1))  # só o nome (chave de idempotência)
              .withColumn("_lote_id", F.regexp_extract(caminho, PADRAO_LOTE, 1))  # lote da ingestão
              .withColumn("_ingestao_ts", F.current_timestamp()))  # quando entrou na Bronze

def ler(entidade, caminhos):  # lê os arquivos conforme o formato da entidade
    if entidade in ("wb_paises", "wb_indicadores"):  # [cabeçalho, [registros]]: tipos diferentes no mesmo array
        esquema = REG_PAISES if entidade == "wb_paises" else REG_INDICADORES  # schema dos registros
        bruto = spark.read.option("wholetext", True).text(caminhos)  # 1 linha por arquivo, texto intacto
        partes = F.from_json("value", "array<string>")  # separa cabeçalho e registros, cada um ainda em texto
        return com_auditoria(bruto.select(
            F.from_json(partes[0], CAB_WB).alias("cabecalho"),  # page, pages, per_page, total
            F.from_json(partes[1], esquema).alias("registros"),  # lista de países ou de valores
            "_metadata"))
    if entidade == "power_clima_diario":  # sem schema, cada dia viraria uma coluna (centenas, diferentes por arquivo)
        return com_auditoria(spark.read.schema(ESQ_POWER).json(caminhos).select("*", "_metadata"))
    if entidade == "eonet_eventos":  # schema explícito: sem ele o tipo de coordinates muda conforme o lote (OB-25)
        return com_auditoria(spark.read.schema(ESQ_EONET_EVENTOS).json(caminhos).select("*", "_metadata"))
    return com_auditoria(spark.read.json(caminhos).select("*", "_metadata"))  # objeto JSON por arquivo; listas ficam aninhadas

# COMMAND ----------

# DBTITLE 1,Gravar cada entidade (append com evolução de schema)
resumo = []  # linhas por entidade
for entidade in ALVO:  # uma tabela por entidade
    caminhos = arquivos_novos(entidade)  # só o que ainda não entrou
    if not caminhos:
        resumo.append((entidade, 0, 0))  # nada novo
        continue
    df = ler(entidade, caminhos).drop("_metadata")  # dado + auditoria
    (df.write.mode("append").option("mergeSchema", "true")  # campo novo na fonte não derruba a carga
       .saveAsTable(f"{CATALOGO}.bronze.{entidade}"))  # Delta gerenciada no Unity Catalog
    resumo.append((entidade, len(caminhos), df.count()))  # arquivos e linhas gravadas
    spark.sql(f"COMMENT ON TABLE {CATALOGO}.bronze.{entidade} IS 'Bronze de {entidade}: JSON da Landing como chegou, com _arquivo_origem, _arquivo_nome, _lote_id e _ingestao_ts'")  # documentação no UC
display(spark.createDataFrame(resumo, "entidade string, arquivos_novos int, linhas_gravadas long"))  # resultado da execução
dbutils.jobs.taskValues.set(key="arquivos_lidos", value=sum(r[1] for r in resumo))  # para o Job

# COMMAND ----------

# DBTITLE 1,Conferência (só leitura)
for entidade in ALVO:  # uma linha de resumo por tabela
    t = f"{CATALOGO}.bronze.{entidade}"  # tabela
    if spark.catalog.tableExists(t):
        display(spark.sql(f"SELECT :entidade AS entidade, count(*) AS linhas, count(DISTINCT _lote_id) AS lotes, count(DISTINCT _arquivo_nome) AS arquivos FROM {t}", args={"entidade": entidade}))  # totais