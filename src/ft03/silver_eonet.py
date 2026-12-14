"""O que faz: transforma a Bronze do EONET em tabelas da Silver (eventos, geometrias, categorias, fontes e pontes).
Por quê: funções puras DataFrame -> DataFrame, sem ler nem gravar; o notebook 03_silver_eonet cuida da leitura, do MERGE e da watermark.
Resultado esperado: uma linha por evento, uma por geometria, uma por categoria e fonte, e as pontes evento x categoria e evento x fonte.

Regras (todas rastreáveis à fonte ou marcadas como regra nossa):
- Versão do evento: vale o lote mais recente da Bronze em que o evento apareceu (regra nossa; o MERGE só atualiza com lote igual ou mais novo).
- Coordenadas: Point = [longitude, latitude] (formato GeoJSON, ordem da doc do EONET). Polygon = anéis de [longitude, latitude].
- Ponto de um Polygon: média dos vértices do anel externo, sem repetir o vértice de fechamento (regra nossa, aproximação; não é o centroide geométrico).
- Geometria sem data, sem ponto ou fora de -90..90 / -180..180 vai para rejeitadas com o motivo, não é descartada em silêncio.
"""
from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F
from pyspark.sql import types as T

FORMATO_DATA = "yyyy-MM-dd'T'HH:mm:ssX"  # ex.: 2025-01-02T00:00:00Z (campo date e closed do EONET)


def _ts(col):
    """Texto ISO do EONET para timestamp; valor fora do formato vira nulo (não derruba a carga no modo ANSI)."""
    return F.try_to_timestamp(col, F.lit(FORMATO_DATA))


def coordenadas_json(df: DataFrame, campo: str = "g.coordinates"):
    """Coordenadas como texto JSON numérico, seja qual for o tipo que a Bronze tiver.

    A leitura sem schema infere array<double> quando só há Point e array<string> quando Point e Polygon se misturam;
    a Bronze com schema explícito guarda o texto JSON. Nos três casos, tirar as aspas devolve o JSON original."""
    tipo = df.select(campo).schema.fields[0].dataType  # tipo da coluna nesta leitura
    texto = F.col(campo) if isinstance(tipo, T.StringType) else F.to_json(F.col(campo))  # texto JSON
    return F.regexp_replace(texto, '"', "")  # ["-120.5","38.2"] vira [-120.5,38.2]


def ocorrencias(bronze: DataFrame) -> DataFrame:
    """Uma linha por evento por arquivo da Bronze (o mesmo evento aparece em várias janelas e lotes)."""
    return (bronze.select(F.explode("events").alias("e"), "_lote_id", "_arquivo_nome")
                  .select(F.col("e.id").alias("evento_id"), "e.title", "e.description", "e.link", "e.closed",
                          "e.categories", "e.sources", "e.geometry", "_lote_id", "_arquivo_nome"))


def ultimo_lote(oc: DataFrame) -> DataFrame:
    """Mantém, para cada evento, só as ocorrências do lote mais recente (o lote é texto yyyyMMddTHHmmssZ, ordenável)."""
    w = Window.partitionBy("evento_id")
    return (oc.withColumn("_lote_max", F.max("_lote_id").over(w))
              .where(F.col("_lote_id") == F.col("_lote_max")).drop("_lote_max"))


def geometrias(oc: DataFrame) -> DataFrame:
    """Uma linha por geometria distinta do evento, com ponto (latitude, longitude) e data da observação."""
    g = oc.select("evento_id", "_lote_id", F.explode("geometry").alias("g"))
    js = coordenadas_json(g)  # texto JSON das coordenadas
    ponto = F.from_json(js, "array<double>")  # Point: [lon, lat]
    anel = F.from_json(js, "array<array<array<double>>>")[0]  # Polygon: anel externo
    vertices = F.slice(anel, 1, F.size(anel) - 1)  # sem o vértice de fechamento

    def media(i):  # média de lon (0) ou lat (1)
        return F.aggregate(vertices, F.lit(0.0), lambda acc, v: acc + v[i]) / F.size(vertices)

    tipo = F.col("g.type")
    saida = g.select(
        "evento_id",
        _ts(F.col("g.date")).alias("data_hora_observacao"),
        tipo.alias("tipo_geometria"),
        F.when(tipo == "Point", ponto[0]).when(tipo == "Polygon", media(0)).alias("longitude"),
        F.when(tipo == "Point", ponto[1]).when(tipo == "Polygon", media(1)).alias("latitude"),
        js.alias("coordenadas_json"),
        F.col("g.magnitudeValue").cast("double").alias("magnitude_valor"),
        F.col("g.magnitudeUnit").alias("magnitude_unidade"),
        "_lote_id")
    saida = saida.withColumn("data_observacao", F.to_date("data_hora_observacao"))
    chave = F.sha2(F.concat_ws("|", "evento_id", F.col("data_hora_observacao").cast("string"), "tipo_geometria", "coordenadas_json"), 256)
    w = Window.partitionBy("geometria_id").orderBy(F.col("_lote_id").desc())  # mesma geometria em vários arquivos: fica a do lote mais novo
    return (saida.withColumn("geometria_id", chave)
                 .withColumn("_n", F.row_number().over(w)).where("_n = 1").drop("_n")
                 .select("geometria_id", "evento_id", "data_observacao", "data_hora_observacao", "tipo_geometria",
                         "latitude", "longitude", "coordenadas_json", "magnitude_valor", "magnitude_unidade", "_lote_id"))


def separar_geometrias(geo: DataFrame):
    """Devolve (válidas, rejeitadas); a rejeitada leva o motivo."""
    motivo = (F.when(F.col("data_observacao").isNull(), "data ausente ou fora do formato")
               .when(F.col("latitude").isNull() | F.col("longitude").isNull(), "sem ponto (tipo de geometria não tratado)")
               .when(~F.col("latitude").between(-90, 90) | ~F.col("longitude").between(-180, 180), "coordenada fora do intervalo"))
    m = geo.withColumn("motivo", motivo)
    return m.where("motivo IS NULL").drop("motivo"), m.where("motivo IS NOT NULL")


def eventos(oc: DataFrame) -> DataFrame:
    """Uma linha por evento. Atributos da ocorrência com mais geometrias (desempate pelo nome do arquivo, determinístico)."""
    w = Window.partitionBy("evento_id").orderBy(F.size("geometry").desc(), F.col("_arquivo_nome").desc())
    fechado = oc.groupBy("evento_id").agg(F.max(_ts(F.col("closed"))).alias("fechado_em"))  # qualquer ocorrência fechada fecha o evento
    base = (oc.withColumn("_n", F.row_number().over(w)).where("_n = 1")
              .select("evento_id", F.col("title").alias("titulo"), F.col("description").alias("descricao"), "link", "_lote_id"))
    return (base.join(fechado, "evento_id", "left")
                .withColumn("status", F.when(F.col("fechado_em").isNull(), "aberto").otherwise("fechado"))
                .select("evento_id", "titulo", "descricao", "link", "status", "fechado_em", "_lote_id"))


def ponte_categorias(oc: DataFrame) -> DataFrame:
    """Evento x categoria (um evento pode ter mais de uma)."""
    return (oc.select("evento_id", F.explode("categories").alias("c"))
              .select("evento_id", F.col("c.id").cast("string").alias("categoria_id")).distinct())


def ponte_fontes(oc: DataFrame) -> DataFrame:
    """Evento x fonte, com o link da fonte para aquele evento."""
    return (oc.select("evento_id", F.explode("sources").alias("s"))
              .select("evento_id", F.col("s.id").alias("fonte_id"), F.col("s.url").alias("url")).dropDuplicates(["evento_id", "fonte_id"]))


def _ultimo_lote_dimensao(bronze: DataFrame) -> DataFrame:
    """Dimensões pequenas vêm em carga completa: vale só o lote mais recente."""
    ultimo = bronze.agg(F.max("_lote_id")).first()[0]
    return bronze.where(F.col("_lote_id") == ultimo)


def categorias(bronze: DataFrame) -> DataFrame:
    """Lista de categorias do endpoint /categories."""
    return (_ultimo_lote_dimensao(bronze).select(F.explode("categories").alias("c"), "_lote_id")
            .select(F.col("c.id").cast("string").alias("categoria_id"), F.col("c.title").alias("titulo"),
                    F.col("c.description").alias("descricao"), F.col("c.link").alias("link"), "_lote_id")
            .dropDuplicates(["categoria_id"]))


def fontes(bronze: DataFrame) -> DataFrame:
    """Lista de fontes do endpoint /sources."""
    return (_ultimo_lote_dimensao(bronze).select(F.explode("sources").alias("s"), "_lote_id")
            .select(F.col("s.id").alias("fonte_id"), F.col("s.title").alias("titulo"),
                    F.col("s.source").alias("site"), F.col("s.link").alias("link"), "_lote_id")
            .dropDuplicates(["fonte_id"]))


# Ordem das coordenadas dos polígonos (OB-36, D-15)
# Observado em 12/12/2026: parte dos polígonos de enchente vem como [latitude, longitude], o contrário do GeoJSON.
# Regra (decisão D-15): testar as duas ordens e ficar com a que cai num país citado no título ("Flood in <país> <id>");
# sem confirmação, a geometria vai para as rejeitadas. O teste espacial (st_intersects) fica no notebook 03_silver_ordem_poligonos.

PADRAO_TITULO_ENCHENTE = r"^Flood in (.+) [0-9]+$"  # formato visto nos títulos das enchentes do EONET


def paises_do_titulo(titulo):
    """Texto com o(s) país(es) do título de enchente (ex.: 'Indonesia, Malaysia, Thailand'); nulo se o título não segue o padrão."""
    parte = F.regexp_extract(titulo, PADRAO_TITULO_ENCHENTE, 1)
    return F.when(parte != "", parte)


def titulo_cita_pais(parte, nome):
    """Verdadeiro se o nome do país aparece como item inteiro da lista do título (separada por vírgula ou ' and ').

    Usa delimitadores para 'Niger' não casar com 'Nigeria' nem 'Guinea' com 'Papua New Guinea'."""
    lista = F.concat(F.lit(", "), F.regexp_replace(parte, " and ", ", "), F.lit(","))  # 'A and B' vira ', A, B,'
    inteira = F.concat(F.lit(", "), parte, F.lit(","))  # para nomes com ' and ' (ex.: Bosnia and Herzegovina)
    alvo = F.concat(F.lit(", "), nome, F.lit(","))
    return F.contains(F.lower(lista), F.lower(alvo)) | F.contains(F.lower(inteira), F.lower(alvo))


def anel_externo(coordenadas_json):
    """Anel externo do Polygon como veio da fonte (lista de pares)."""
    return F.from_json(coordenadas_json, "array<array<array<double>>>")[0]


def medias_anel(anel):
    """(média do 1º número, média do 2º número) dos vértices, sem o vértice de fechamento."""
    vertices = F.slice(anel, 1, F.size(anel) - 1)

    def media(i):  # média do número da posição i
        return F.aggregate(vertices, F.lit(0.0), lambda acc, v: acc + v[i]) / F.size(vertices)

    return media(0), media(1)


def anel_no_intervalo(anel, i_lon, i_lat):
    """Verdadeiro se todos os vértices ficam em -180..180 (posição i_lon) e -90..90 (posição i_lat)."""
    return F.forall(anel, lambda v: (F.abs(v[i_lon]) <= 180) & (F.abs(v[i_lat]) <= 90))


def poligono_geojson(anel, trocar: bool):
    """GeoJSON do Polygon (só o anel externo), na ordem da fonte ou com os pares trocados."""
    pares = F.transform(anel, lambda v: F.array(v[1], v[0])) if trocar else anel
    return F.concat(F.lit('{"type":"Polygon","coordinates":['), F.to_json(pares), F.lit("]}"))


def decidir_ordem(tem_titulo, casa_fonte, casa_trocada):
    """fonte | trocada | nao_confirmada | sem_titulo (a fonte vence quando as duas ordens casam)."""
    return (F.when(~tem_titulo, "sem_titulo")
             .when(casa_fonte, "fonte")
             .when(casa_trocada, "trocada")
             .otherwise("nao_confirmada"))
