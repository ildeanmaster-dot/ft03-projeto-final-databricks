"""O que faz: criar tabela com comentários e fazer MERGE pela chave, do mesmo jeito em todos os notebooks da Silver.
Por quê: evita repetir SQL de MERGE em cada notebook; o MERGE é o que torna a carga reexecutável sem duplicar (ADR-004).
Resultado esperado: (tabela, inseridas, atualizadas) para o resumo de cada execução."""


def criar_tabela(spark, nome, colunas, comentario, cluster=None):
    """CREATE TABLE IF NOT EXISTS: na primeira vez cria; depois não mexe no que existe."""
    agrupar = f"CLUSTER BY ({cluster})" if cluster else ""  # liquid clustering só onde há filtro frequente
    spark.sql(f"CREATE TABLE IF NOT EXISTS {nome} ({colunas}) USING DELTA {agrupar} COMMENT '{comentario}'")


def merge(spark, alvo, origem, chave, atualizar=True, so_mais_novo=False):
    """MERGE da view `origem` na tabela `alvo` pela lista `chave`.

    atualizar=False: só insere (pontes). so_mais_novo=True: só atualiza quando o lote da origem é igual ou mais novo."""
    cond = " AND ".join(f"t.{c} = s.{c}" for c in chave)
    filtro = " AND s._lote_id >= t._lote_id" if so_mais_novo else ""
    quando = f"WHEN MATCHED{filtro} THEN UPDATE SET * " if atualizar else ""
    m = spark.sql(f"MERGE INTO {alvo} t USING {origem} s ON {cond} {quando}WHEN NOT MATCHED THEN INSERT *").first()
    return (alvo.split(".")[-1], int(m["num_inserted_rows"]), int(m["num_updated_rows"]))
