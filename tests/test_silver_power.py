"""Testes da Silver do POWER. Precisam de pyspark e Java; sem eles, são pulados."""
import pytest

pytest.importorskip("pyspark")
from pyspark.sql import SparkSession  # noqa: E402

from ft03 import silver_power as sp  # noqa: E402

ESQ = ("header struct<fill_value: double, time_standard: string>, properties struct<parameter: map<string, map<string, double>>>, "
       "_lote_id string, _arquivo_nome string")


@pytest.fixture(scope="session")
def spark():
    s = SparkSession.builder.master("local[1]").config("spark.ui.enabled", "false").config("spark.sql.ansi.enabled", "true").getOrCreate()
    yield s
    s.stop()


def arquivo(lote, lat, lon, t2m, chuva):
    nome = f"power_clima_diario_{lote}_{lat}_{lon}_20250101_20250102.json"
    return ((-999.0, "LST"), ({"T2M": t2m, "PRECTOTCORR": chuva},), lote, nome)


def test_pivot_ausente_e_lote_novo(spark):
    df = spark.createDataFrame([
        arquivo("20261210T000000Z", -12.5, 38.0, {"20250101": 25.1, "20250102": -999.0}, {"20250101": 0.0, "20250102": 3.2}),
        arquivo("20261211T000000Z", -12.5, 38.0, {"20250102": 26.0}, {"20250102": 3.3}),
    ], ESQ)
    r = {str(x.data): x for x in sp.clima_diario(df).collect()}
    assert (r["2025-01-01"].lat_ponto, r["2025-01-01"].lon_ponto) == (-12.5, 38.0)
    assert r["2025-01-01"].temperatura_media_c == 25.1 and r["2025-01-01"].temperatura_max_c is None
    assert r["2025-01-02"].temperatura_media_c == 26.0 and r["2025-01-02"].precipitacao_mm_dia == 3.3  # lote novo vence


def test_ausente_vira_nulo(spark):
    df = spark.createDataFrame([arquivo("L1", 1.5, -0.5, {"20250102": -999.0}, {"20250102": 1.0})], ESQ)
    x = sp.clima_diario(df).first()
    assert x.temperatura_media_c is None and x.precipitacao_mm_dia == 1.0 and (x.lat_ponto, x.lon_ponto) == (1.5, -0.5)
