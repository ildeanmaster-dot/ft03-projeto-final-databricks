"""O que faz: criar tabela com comentários e fazer MERGE pela chave, do mesmo jeito em todos os notebooks da Silver.
Por quê: evita repetir SQL de MERGE em cada notebook; o MERGE é o que torna a carga reexecutável sem duplicar (ADR-004).
Resultado esperado: (tabela, inseridas, atualizadas) para o resumo de cada execução."""
from __future__ import annotations

from collections.abc import Sequence  # lista de colunas da chave
from typing import Any  # a SparkSession não é importada aqui para o módulo rodar sem pyspark nos testes


def literal_sql(texto: str) -> str:
    """Texto entre aspas simples para SQL, com barra invertida e apóstrofo escapados (BP-05).

    No Spark SQL a barra invertida é o caractere de escape do literal (padrão de spark.sql.parser.escapedStringLiterals)."""
    return "'" + texto.replace("\\", "\\\\").replace("'", "\\'") + "'"


def criar_tabela(spark: Any, nome: str, colunas: str, comentario: str, cluster: str | None = None) -> None:
    """CREATE TABLE IF NOT EXISTS: na primeira vez cria; depois não mexe no que existe."""
    agrupar = f"CLUSTER BY ({cluster})" if cluster else ""  # liquid clustering só onde há filtro frequente
    spark.sql(f"CREATE TABLE IF NOT EXISTS {nome} ({colunas}) USING DELTA {agrupar} COMMENT {literal_sql(comentario)}")


def merge(spark: Any, alvo: str, origem: str, chave: Sequence[str], atualizar: bool = True,
          so_mais_novo: bool = False) -> tuple[str, int, int]:
    """MERGE da view `origem` na tabela `alvo` pela lista `chave`.

    atualizar=False: só insere (pontes). so_mais_novo=True: só atualiza quando o lote da origem é igual ou mais novo."""
    if not chave:  # sem chave o MERGE casaria tudo com tudo
        raise ValueError("merge precisa de pelo menos uma coluna de chave")
    cond = " AND ".join(f"t.{c} = s.{c}" for c in chave)
    filtro = " AND s._lote_id >= t._lote_id" if so_mais_novo else ""
    quando = f"WHEN MATCHED{filtro} THEN UPDATE SET * " if atualizar else ""
    m = spark.sql(f"MERGE INTO {alvo} t USING {origem} s ON {cond} {quando}WHEN NOT MATCHED THEN INSERT *").first()
    return (alvo.split(".")[-1], int(m["num_inserted_rows"]), int(m["num_updated_rows"]))
