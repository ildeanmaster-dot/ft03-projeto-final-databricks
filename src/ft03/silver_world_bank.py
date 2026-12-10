"""O que faz: transforma a Bronze do World Bank (países e indicadores) e do Natural Earth (polígonos) em tabelas da Silver.
Por quê: funções puras DataFrame -> DataFrame; os notebooks 03_silver_world_bank e 03_silver_referencia fazem leitura, MERGE e conferência.
Resultado esperado: uma linha por país ou agregado, uma por país x indicador x ano, uma por polígono de país.

Regras:
- Agregado do World Bank: `region.value` = 'Aggregates' no /country (campo da fonte). A regra é conferida na Silver (RQ-07).
- Versão: vale o lote mais recente da Bronze (regra nossa).
- Valor nulo de indicador é mantido: a fonte não publicou o ano (não é zero).
- Polígono: o GeoJSON da geometria é remontado como texto para `st_geomfromgeojson` (o leitor sem schema pode guardar as coordenadas como texto).
"""
from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F
from pyspark.sql import types as T


def _mais_recente(df: DataFrame, chave: list) -> DataFrame:
    """Uma linha por chave: a do lote mais recente (desempate pelo nome do arquivo, determinístico)."""
    w = Window.partitionBy(*chave).orderBy(F.col("_lote_id").desc(), F.col("_arquivo_nome").desc())
    return df.withColumn("_n", F.row_number().over(w)).where("_n = 1").drop("_n")


def paises(bronze: DataFrame) -> DataFrame:
    """silver.wb_paises: país ou agregado do /country."""
    r = bronze.select(F.explode("registros").alias("r"), "_lote_id", "_arquivo_nome")
    saida = r.select(
        F.col("r.id").alias("pais_id"), F.col("r.iso2Code").alias("iso2"), F.col("r.name").alias("nome"),
        F.col("r.region.id").alias("regiao_id"), F.col("r.region.value").alias("regiao"),
        F.col("r.incomeLevel.id").alias("renda_id"), F.col("r.incomeLevel.value").alias("faixa_renda"),
        F.col("r.lendingType.value").alias("tipo_emprestimo"), F.nullif(F.col("r.capitalCity"), F.lit("")).alias("capital"),
        F.expr("try_cast(nullif(r.latitude, '') AS DOUBLE)").alias("latitude"),
        F.expr("try_cast(nullif(r.longitude, '') AS DOUBLE)").alias("longitude"),
        (F.col("r.region.value") == "Aggregates").alias("eh_agregado"),
        "_lote_id", "_arquivo_nome")
    return _mais_recente(saida, ["pais_id"]).drop("_arquivo_nome")


def indicadores(bronze: DataFrame):
    """silver.wb_indicadores: um valor por país x indicador x ano. Devolve (válidas, rejeitadas com motivo)."""
    r = bronze.select(F.explode("registros").alias("r"), "_lote_id", "_arquivo_nome")
    saida = r.select(
        F.nullif(F.col("r.countryiso3code"), F.lit("")).alias("pais_id"), F.col("r.country.value").alias("pais_nome"),
        F.col("r.indicator.id").alias("indicador_id"), F.col("r.indicator.value").alias("indicador_nome"),
        F.expr("try_cast(r.date AS INT)").alias("ano"), F.col("r.value").cast("double").alias("valor"),
        F.nullif(F.col("r.unit"), F.lit("")).alias("unidade"), F.nullif(F.col("r.obs_status"), F.lit("")).alias("status_observacao"),
        F.col("r.decimal").alias("casas_decimais"), "_lote_id", "_arquivo_nome")
    motivo = (F.when(F.col("pais_id").isNull(), "countryiso3code vazio")
               .when(F.col("ano").isNull(), "ano fora do formato"))
    m = saida.withColumn("motivo", motivo)
    validas = _mais_recente(m.where("motivo IS NULL"), ["pais_id", "indicador_id", "ano"]).drop("motivo", "_arquivo_nome")
    return validas, m.where("motivo IS NOT NULL").drop("_arquivo_nome")


def _texto_coordenadas(df: DataFrame, campo: str):
    """Coordenadas em texto JSON numérico, seja qual for o tipo inferido (mesma ideia da Silver do EONET)."""
    tipo = df.select(campo).schema.fields[0].dataType
    texto = F.col(campo) if isinstance(tipo, T.StringType) else F.to_json(F.col(campo))
    return F.regexp_replace(texto, '"', "")  # as coordenadas só têm números e colchetes


def poligonos_paises(bronze: DataFrame) -> DataFrame:
    """silver.ref_paises_poligonos: um país do Natural Earth por linha, com a geometria em GeoJSON."""
    ultimo = bronze.agg(F.max("_lote_id")).first()[0]  # carga completa: vale o último lote
    f = bronze.where(F.col("_lote_id") == ultimo).select(F.explode("features").alias("f"), "_lote_id")
    coords = _texto_coordenadas(f, "f.geometry.coordinates")
    p = "f.properties."
    return f.select(
        F.col(p + "ADM0_A3").alias("pais_ne_id"), F.col(p + "ISO_A3").alias("iso_a3"), F.col(p + "ISO_A3_EH").alias("iso_a3_eh"),
        F.col(p + "WB_A3").alias("wb_a3"), F.col(p + "NAME").alias("nome"), F.col(p + "NAME_PT").alias("nome_pt"),
        F.col(p + "CONTINENT").alias("continente"), F.col(p + "REGION_WB").alias("regiao_wb"),
        F.col(p + "INCOME_GRP").alias("faixa_renda_ne"), F.col(p + "POP_EST").cast("double").alias("populacao_estimada_ne"),
        F.col("f.geometry.type").alias("tipo_geometria"),
        F.concat(F.lit('{"type":"'), F.col("f.geometry.type"), F.lit('","coordinates":'), coords, F.lit("}")).alias("geometria_geojson"),
        "_lote_id")
