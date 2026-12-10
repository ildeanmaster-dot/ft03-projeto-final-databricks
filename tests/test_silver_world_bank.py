"""Testes das regras da Silver do World Bank e dos polígonos. Precisam de pyspark e Java; sem eles, são pulados."""
import json

import pytest

pytest.importorskip("pyspark")
from pyspark.sql import SparkSession  # noqa: E402

from ft03 import silver_world_bank as wb  # noqa: E402

ID = "struct<id: string, iso2code: string, value: string>"
REG_PAISES = (f"array<struct<id: string, iso2Code: string, name: string, region: {ID}, adminregion: {ID}, incomeLevel: {ID}, "
              f"lendingType: {ID}, capitalCity: string, longitude: string, latitude: string>>")
REG_IND = ("array<struct<indicator: struct<id: string, value: string>, country: struct<id: string, value: string>, countryiso3code: string, "
           "date: string, value: double, unit: string, obs_status: string, decimal: int>>")


@pytest.fixture(scope="session")
def spark():
    s = (SparkSession.builder.master("local[1]").config("spark.ui.enabled", "false")
         .config("spark.sql.ansi.enabled", "true").getOrCreate())
    yield s
    s.stop()


def reg(region, iso3, lat="-15.8"):
    return {"id": iso3, "iso2Code": iso3[:2], "name": iso3, "region": {"id": "X", "iso2code": "X", "value": region},
            "adminregion": None, "incomeLevel": {"id": "UMC", "iso2code": "XT", "value": "Upper middle income"},
            "lendingType": {"id": "IBD", "iso2code": "XF", "value": "IBRD"}, "capitalCity": "", "longitude": "", "latitude": lat}


def test_paises_separa_agregado_e_fica_lote_novo(spark):
    linhas = [([reg("Latin America & Caribbean", "BRA", "-15.8")], "L1", "a"), ([reg("Aggregates", "AFE")], "L1", "a"),
              ([reg("Latin America & Caribbean", "BRA", "-16.0")], "L2", "b")]
    df = spark.createDataFrame(linhas, f"registros {REG_PAISES}, _lote_id string, _arquivo_nome string")
    r = {x.pais_id: x for x in wb.paises(df).collect()}
    assert r["AFE"].eh_agregado and not r["BRA"].eh_agregado
    assert r["BRA"].latitude == -16.0 and r["BRA"].capital is None and r["AFE"].longitude is None


def ind(iso3, ano, valor):
    return {"indicator": {"id": "SP.POP.TOTL", "value": "Population, total"}, "country": {"id": "BR", "value": "Brazil"},
            "countryiso3code": iso3, "date": ano, "value": valor, "unit": "", "obs_status": "", "decimal": 0}


def test_indicadores_chave_nulo_e_rejeitadas(spark):
    linhas = [([ind("BRA", "2023", 1.0), ind("BRA", "2024", None), ind("", "2024", 5.0)], "L1", "a"),
              ([ind("BRA", "2023", 2.0)], "L2", "b")]
    df = spark.createDataFrame(linhas, f"registros {REG_IND}, _lote_id string, _arquivo_nome string")
    validas, rejeitadas = wb.indicadores(df)
    v = {(x.pais_id, x.ano): x.valor for x in validas.collect()}
    assert v == {("BRA", 2023): 2.0, ("BRA", 2024): None}  # lote novo vence; nulo é mantido
    assert [x.motivo for x in rejeitadas.collect()] == ["countryiso3code vazio"]


def test_poligono_vira_geojson_valido(spark, tmp_path):
    fc = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"ADM0_A3": "AAA", "ISO_A3": "AAA", "ISO_A3_EH": "AAA", "WB_A3": "AAA", "NAME": "A", "NAME_PT": "A",
                                           "CONTINENT": "X", "REGION_WB": "X", "INCOME_GRP": "1", "POP_EST": 10},
         "geometry": {"type": "Polygon", "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 0]]]}},
        {"type": "Feature", "properties": {"ADM0_A3": "BBB", "ISO_A3": "-99", "ISO_A3_EH": "BBB", "WB_A3": "-99", "NAME": "B", "NAME_PT": "B",
                                           "CONTINENT": "X", "REGION_WB": "X", "INCOME_GRP": "1", "POP_EST": 20},
         "geometry": {"type": "MultiPolygon", "coordinates": [[[[0, 0], [1, 0], [1, 1], [0, 0]]], [[[5, 5], [6, 5], [6, 6], [5, 5]]]]}}]}
    p = tmp_path / "ne.json"
    p.write_text(json.dumps(fc))
    from pyspark.sql import functions as F
    df = spark.read.json(str(p)).withColumn("_lote_id", F.lit("L1"))
    r = {x.pais_ne_id: x for x in wb.poligonos_paises(df).collect()}
    for x in r.values():
        g = json.loads(x.geometria_geojson)  # precisa ser JSON válido
        assert g["type"] == x.tipo_geometria
    assert json.loads(r["BBB"].geometria_geojson)["coordinates"][1][0][0] == [5, 5]
