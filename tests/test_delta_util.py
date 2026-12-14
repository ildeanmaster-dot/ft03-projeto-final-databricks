"""Testes do delta_util sem Spark: uma sessão falsa guarda o SQL que receberia (BP-05)."""
import pytest

from ft03 import delta_util as du


class SparkFalso:
    def __init__(self, metricas=None):
        self.comandos = []  # SQL recebido, em ordem
        self.metricas = metricas or {"num_inserted_rows": 2, "num_updated_rows": 1}

    def sql(self, texto):
        self.comandos.append(texto)
        return self

    def first(self):
        return self.metricas


def test_literal_sql_escapa_apostrofo_e_barra():
    assert du.literal_sql("Eventos d'água") == "'Eventos d\\'água'"
    assert du.literal_sql("a\\b") == "'a\\\\b'"


def test_criar_tabela_com_apostrofo_no_comentario():
    s = SparkFalso()
    du.criar_tabela(s, "c.silver.t", "id STRING", "Tabela d'eventos", cluster="id")
    assert s.comandos == ["CREATE TABLE IF NOT EXISTS c.silver.t (id STRING) USING DELTA CLUSTER BY (id) COMMENT 'Tabela d\\'eventos'"]


def test_merge_so_mais_novo_monta_condicao_e_devolve_contagem():
    s = SparkFalso()
    r = du.merge(s, "c.silver.t", "v_origem", ["a", "b"], so_mais_novo=True)
    assert "ON t.a = s.a AND t.b = s.b WHEN MATCHED AND s._lote_id >= t._lote_id THEN UPDATE SET *" in s.comandos[0]
    assert r == ("t", 2, 1)


def test_merge_so_insere_quando_atualizar_falso():
    s = SparkFalso()
    du.merge(s, "c.silver.p", "v", ["a"], atualizar=False)
    assert "WHEN MATCHED" not in s.comandos[0]


def test_merge_sem_chave_falha():
    with pytest.raises(ValueError):
        du.merge(SparkFalso(), "c.silver.t", "v", [])
