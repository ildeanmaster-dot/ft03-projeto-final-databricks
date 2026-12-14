"""Testes das regras da Silver do EONET. Precisam de pyspark e Java; sem eles, são pulados."""
import json

import pytest

pyspark = pytest.importorskip("pyspark")  # no PC sem pyspark o teste é pulado; no container ele roda
from pyspark.sql import SparkSession  # noqa: E402

from ft03 import silver_eonet as se  # noqa: E402

ESQ_EVENTOS = ("title string, description string, link string, events array<struct<id: string, title: string, description: string, "
               "link: string, closed: string, categories: array<struct<id: string, title: string>>, "
               "sources: array<struct<id: string, url: string>>, geometry: array<struct<magnitudeValue: double, "
               "magnitudeUnit: string, date: string, type: string, coordinates: string>>>>")


@pytest.fixture(scope="session")
def spark():
    s = (SparkSession.builder.master("local[1]").config("spark.ui.enabled", "false")
         .config("spark.sql.session.timeZone", "UTC").config("spark.sql.ansi.enabled", "true").getOrCreate())
    yield s
    s.stop()


def evento(id_, geoms, closed=None, cats=("wildfires",), fontes_=("IRWIN",)):
    return {"id": id_, "title": f"Evento {id_}", "description": None, "link": "l", "closed": closed,
            "categories": [{"id": c, "title": c} for c in cats], "sources": [{"id": f, "url": f"u/{f}"} for f in fontes_],
            "geometry": geoms}


def ponto(data, lon, lat, mag=None):
    return {"magnitudeValue": mag, "magnitudeUnit": "kts" if mag else None, "date": data, "type": "Point", "coordinates": [lon, lat]}


def bronze(spark, tmp_path, arquivos, inferir=False):
    """Grava cada arquivo como a Landing (json.dumps numa linha) e lê como a Bronze."""
    linhas = []
    for nome, lote, eventos in arquivos:
        p = tmp_path / nome
        p.write_text(json.dumps({"title": "EONET Events", "description": "", "link": "", "events": eventos}))
        linhas.append((str(p), lote, nome))
    leitor = spark.read if inferir else spark.read.schema(ESQ_EVENTOS)
    df = leitor.json([linha[0] for linha in linhas]).select("*", "_metadata.file_name")
    mapa = spark.createDataFrame([(linha[2], linha[1]) for linha in linhas], "file_name string, _lote_id string")
    return df.join(mapa, "file_name").withColumnRenamed("file_name", "_arquivo_nome")


POLIGONO = {"magnitudeValue": None, "magnitudeUnit": None, "date": "2025-01-05T00:00:00Z", "type": "Polygon",
            "coordinates": [[[0.0, 0.0], [2.0, 0.0], [2.0, 4.0], [0.0, 4.0], [0.0, 0.0]]]}


@pytest.mark.parametrize("inferir", [False, True])
def test_ponto_e_poligono(spark, tmp_path, inferir):
    b = bronze(spark, tmp_path, [("a.json", "20261210T000000Z", [evento("E1", [ponto("2025-01-02T00:00:00Z", -120.5, 38.25)]),
                                                                  evento("E2", [POLIGONO])])], inferir)
    g = {r.evento_id: r for r in se.geometrias(se.ocorrencias(b)).collect()}
    assert (g["E1"].longitude, g["E1"].latitude, g["E1"].tipo_geometria) == (-120.5, 38.25, "Point")
    assert (g["E2"].longitude, g["E2"].latitude) == (1.0, 2.0)  # média dos 4 vértices, sem o de fechamento
    assert str(g["E1"].data_observacao) == "2025-01-02"


def test_ponto_puro_inferido_como_double(spark, tmp_path):
    b = bronze(spark, tmp_path, [("a.json", "L1", [evento("E1", [ponto("2025-01-02T00:00:00Z", 10.0, -5.0)])])], inferir=True)
    r = se.geometrias(se.ocorrencias(b)).first()
    assert (r.longitude, r.latitude) == (10.0, -5.0)


def test_ultimo_lote_e_geometria_sem_duplicar(spark, tmp_path):
    g1 = ponto("2025-01-02T00:00:00Z", 1.0, 1.0, 35.0)
    g2 = ponto("2025-01-03T00:00:00Z", 2.0, 2.0, 40.0)
    b = bronze(spark, tmp_path, [
        ("jan_L1.json", "20261210T115256Z", [evento("E1", [g1])]),
        ("jan_L2.json", "20261210T121614Z", [evento("E1", [g1])]),
        ("abertos_L2.json", "20261210T121614Z", [evento("E1", [g1, g2], closed="2025-01-04T00:00:00Z")]),
    ])
    oc = se.ultimo_lote(se.ocorrencias(b))
    assert {r._lote_id for r in oc.collect()} == {"20261210T121614Z"}
    assert se.geometrias(oc).count() == 2  # g1 aparece em dois arquivos e conta uma vez
    ev = se.eventos(oc).collect()
    assert len(ev) == 1 and ev[0].status == "fechado" and str(ev[0].fechado_em) == "2025-01-04 00:00:00"


def test_rejeitadas_com_motivo(spark, tmp_path):
    b = bronze(spark, tmp_path, [("a.json", "L1", [evento("E1", [ponto("sem data", 1.0, 1.0), ponto("2025-01-02T00:00:00Z", 200.0, 1.0)])])])
    validas, rejeitadas = se.separar_geometrias(se.geometrias(se.ocorrencias(b)))
    assert validas.count() == 0
    assert sorted(r.motivo for r in rejeitadas.collect()) == ["coordenada fora do intervalo", "data ausente ou fora do formato"]


def test_pontes(spark, tmp_path):
    b = bronze(spark, tmp_path, [("a.json", "L1", [evento("E1", [ponto("2025-01-02T00:00:00Z", 1.0, 1.0)], cats=("severeStorms", "floods"), fontes_=("JTWC", "GDACS"))])])
    oc = se.ocorrencias(b)
    assert se.ponte_categorias(oc).count() == 2 and se.ponte_fontes(oc).count() == 2


def test_paises_do_titulo_e_casamento(spark):
    from pyspark.sql import functions as F
    df = spark.createDataFrame([
        ("Flood in Bangladesh 1104015", "Bangladesh", True),
        ("Flood in Indonesia, Malaysia, Thailand 1103646", "Malaysia", True),
        ("Flood in Nigeria 1104105", "Niger", False),
        ("Flood in Papua New Guinea 1", "Guinea", False),
        ("Flood in Bosnia and Herzegovina 2", "Bosnia and Herzegovina", True),
        ("Flood in Spain and Portugal 3", "portugal", True),
        ("Sharpe Wildfire, Baca, Colorado", "Colorado", None),
    ], "titulo string, nome string, esperado boolean")
    r = df.select("esperado", se.titulo_cita_pais(se.paises_do_titulo(F.col("titulo")), F.col("nome")).alias("casa")).collect()
    assert [x.casa for x in r] == [x.esperado for x in r]


def test_ordem_poligono(spark):
    from pyspark.sql import functions as F
    js = json.dumps([[[24.0, 91.0], [24.0, 92.0], [25.0, 92.0], [24.0, 91.0]]])  # [lat, lon] como nas enchentes rejeitadas
    df = spark.createDataFrame([(js,)], "c string").select(se.anel_externo(F.col("c")).alias("a"))
    m0, m1 = se.medias_anel(F.col("a"))
    r = df.select(m0.alias("m0"), m1.alias("m1"),
                  se.anel_no_intervalo(F.col("a"), 0, 1).alias("fonte_ok"), se.anel_no_intervalo(F.col("a"), 1, 0).alias("trocada_ok"),
                  se.poligono_geojson(F.col("a"), True).alias("g")).first()
    assert (round(r.m0, 4), round(r.m1, 4)) == (24.3333, 91.6667)  # sem o vértice de fechamento
    assert (r.fonte_ok, r.trocada_ok) == (False, True)  # latitude 91 é impossível na ordem da fonte
    assert json.loads(r.g) == {"type": "Polygon", "coordinates": [[[91.0, 24.0], [92.0, 24.0], [92.0, 25.0], [91.0, 24.0]]]}
    d = spark.createDataFrame([(True, True, True), (True, False, True), (True, False, False), (False, True, False)], "t boolean, f boolean, x boolean")
    assert [x.o for x in d.select(se.decidir_ordem(F.col("t"), F.col("f"), F.col("x")).alias("o")).collect()] == ["fonte", "trocada", "nao_confirmada", "sem_titulo"]
