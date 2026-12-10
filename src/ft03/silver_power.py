"""O que faz: transforma a Bronze do NASA POWER (um arquivo por ponto e período) em uma linha por ponto e dia.
Por quê: a PN-03 compara o clima dos dias do evento com os 30 dias anteriores; a ingestão do POWER usa esta tabela para não pedir de novo o que já tem.
Resultado esperado: silver.power_clima_diario com lat_ponto, lon_ponto, data e as 6 medidas.

Regras:
- lat_ponto e lon_ponto são os valores pedidos (grade de 0,5 grau, regra nossa), lidos do nome do arquivo gravado pela ingestão.
- Valor igual a `header.fill_value` (-999.0 no 00e) vira nulo: é dado ausente na fonte (RQ-05).
- Mesmo ponto e dia em dois lotes: vale o lote mais recente (dias recentes podem ser revisados pela fonte).
- Datas em LST (`header.time_standard`), como a fonte entrega.
"""
from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F

PADRAO_ARQUIVO = r"_(-?\d+(?:\.\d+)?)_(-?\d+(?:\.\d+)?)_(\d{8})_(\d{8})\.json$"  # <lat>_<lon>_<inicio>_<fim>.json (sufixo da ingestão)
COLUNAS = {"T2M": "temperatura_media_c", "T2M_MAX": "temperatura_max_c", "T2M_MIN": "temperatura_min_c",
           "PRECTOTCORR": "precipitacao_mm_dia", "WS10M": "vento_10m_m_s", "RH2M": "umidade_relativa_pct"}  # parâmetro da fonte -> coluna


def clima_diario(bronze: DataFrame) -> DataFrame:
    """Uma linha por ponto e dia, com os 6 parâmetros em colunas."""
    nome = F.col("_arquivo_nome")
    arq = bronze.select(
        F.regexp_extract(nome, PADRAO_ARQUIVO, 1).cast("double").alias("lat_ponto"),
        F.regexp_extract(nome, PADRAO_ARQUIVO, 2).cast("double").alias("lon_ponto"),
        F.col("header.fill_value").alias("_ausente"), F.col("header.time_standard").alias("padrao_horario"),
        F.explode("properties.parameter").alias("parametro", "serie"), "_lote_id", "_arquivo_nome")
    dias = arq.select("*", F.explode("serie").alias("dia", "valor")).drop("serie")
    dias = (dias.withColumn("data", F.to_date(F.try_to_timestamp(F.col("dia"), F.lit("yyyyMMdd"))))
                .withColumn("valor", F.when(F.col("valor") == F.col("_ausente"), None).otherwise(F.col("valor"))))
    largo = (dias.groupBy("lat_ponto", "lon_ponto", "data", "padrao_horario", "_lote_id", "_arquivo_nome")
                 .pivot("parametro", list(COLUNAS)).agg(F.first("valor")))  # parâmetros fixos: colunas estáveis
    w = Window.partitionBy("lat_ponto", "lon_ponto", "data").orderBy(F.col("_lote_id").desc(), F.col("_arquivo_nome").desc())
    return (largo.withColumn("_n", F.row_number().over(w)).where("_n = 1").drop("_n")
                 .select("lat_ponto", "lon_ponto", "data", *[F.col(p).alias(c) for p, c in COLUNAS.items()], "padrao_horario", "_lote_id"))
