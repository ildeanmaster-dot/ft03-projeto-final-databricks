# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 03 Silver: pontos que o POWER deve buscar (recorte da PN-03)
# MAGIC **O que faz:** monta `silver.power_pontos_alvo`, a lista de pontos (grade de 0,5 grau) e o período de clima de cada um. A ingestão do POWER lê esta tabela.
# MAGIC **Por quê:** todas as observações dariam 11.397 pontos (cerca de 228 lotes). O recorte escolhido pelo Freitas em 10/12/2026 (D-14) fica em torno de 1.370 pontos.
# MAGIC **Resultado esperado:** uma linha por ponto; reconstruída a cada execução (tabela pequena, sempre igual para os mesmos eventos).
# MAGIC
# MAGIC | Regra (D-14, regra nossa) | Detalhe |
# MAGIC |---|---|
# MAGIC | Um ponto por evento | a 1ª observação do evento (menor `data_hora_observacao`) |
# MAGIC | Categorias completas | severeStorms, seaLakeIce, floods, volcanoes (`config.POWER_CATEGORIAS_COMPLETAS`) |
# MAGIC | Incêndios | amostra fixa: evento entra se os 8 primeiros dígitos do sha256 do `evento_id`, como fração, ficam abaixo de `config.POWER_FRACAO_INCENDIOS` (0,017, cerca de 300 eventos). Não muda quando chegam eventos novos |
# MAGIC | Período | 30 dias antes da 1ª observação até a última observação do evento (limitado a hoje na ingestão) |
# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
S, B = f"{CATALOGO}.silver", f"{CATALOGO}.bronze"  # prefixos
print(CATALOGO)  # conferência

# COMMAND ----------

# DBTITLE 1,Importar o código do repositório (src/ft03)
import sys  # caminho de importação
import importlib.metadata as _md  # para saber se o pacote ft03 veio instalado
try:
    VERSAO_FT03 = _md.version("ft03")  # no Job, o pacote vem da wheel do ambiente do Job (MLH-11)
except _md.PackageNotFoundError:
    VERSAO_FT03 = None  # rodando à mão na Git folder: o pacote vem do src/, como antes
if VERSAO_FT03 is None:
    CAMINHO_NB = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()  # este notebook na Git folder
    RAIZ_REPO = "/Workspace" + CAMINHO_NB.rsplit("/notebooks/", 1)[0]  # raiz da Git folder
    if RAIZ_REPO + "/src" not in sys.path:
        sys.path.insert(0, RAIZ_REPO + "/src")  # deixa o pacote ft03 importável
    for _m in [m for m in sys.modules if m == "ft03" or m.startswith("ft03.")]:
        del sys.modules[_m]  # sempre lê a versão atual do src depois de um Pull (OB-30)
print("ft03:", f"wheel {VERSAO_FT03}" if VERSAO_FT03 else "src da Git folder")  # mostra de onde veio o código
from ft03 import config  # recorte do POWER (D-14)
from ft03.delta_util import criar_tabela, merge  # CREATE TABLE e MERGE padronizados
from pyspark.sql import functions as F  # funções do Spark

# COMMAND ----------

# DBTITLE 1,Criar a tabela (só na primeira vez), com comentário em cada coluna
criar_tabela(spark, f"{S}.power_pontos_alvo", """lat_ponto DOUBLE NOT NULL COMMENT 'Latitude na grade de 0,5 grau (regra nossa)',
    lon_ponto DOUBLE NOT NULL COMMENT 'Longitude na grade de 0,5 grau (regra nossa)', inicio DATE COMMENT '30 dias antes da 1ª observação dos eventos do ponto',
    fim DATE COMMENT 'Última observação dos eventos do ponto', eventos INT COMMENT 'Eventos que usam o ponto',
    categorias STRING COMMENT 'Categorias dos eventos do ponto', recorte STRING COMMENT 'categoria completa ou amostra de incêndios (D-14)',
    _atualizado_em TIMESTAMP COMMENT 'Quando a lista foi montada'""",
    "Silver: pontos e períodos que a ingestão do POWER busca (recorte da PN-03, D-14)")

# COMMAND ----------

# DBTITLE 1,Montar a lista de pontos (reescreve a tabela inteira: ela é derivada da Silver do EONET)
passo, antes = config.GRADE_GRAUS, config.POWER_DIAS_ANTES  # grade e janela anterior
completas = ", ".join(f"'{c}'" for c in config.POWER_CATEGORIAS_COMPLETAS)  # categorias inteiras
spark.sql(f"""
    INSERT OVERWRITE {S}.power_pontos_alvo
    WITH primeira AS (
        SELECT evento_id, latitude, longitude, data_observacao,
               row_number() OVER (PARTITION BY evento_id ORDER BY data_hora_observacao, geometria_id) AS n
        FROM {S}.eonet_geometrias),
    ev AS (
        SELECT p.evento_id, c.categoria_id, p.data_observacao AS primeira_data, e.data_ultima_observacao,
               round(floor(p.latitude / {passo} + 0.5) * {passo}, 4) AS lat_ponto,   -- mesma regra de fontes.ponto_grade
               round(floor(p.longitude / {passo} + 0.5) * {passo}, 4) AS lon_ponto,
               CASE WHEN c.categoria_id IN ({completas}) THEN 'categoria completa'
                    WHEN c.categoria_id = 'wildfires'
                         AND CAST(conv(substr(sha2(p.evento_id, 256), 1, 8), 16, 10) AS BIGINT) / 4294967295.0 < {config.POWER_FRACAO_INCENDIOS}
                    THEN 'amostra de incêndios' END AS recorte
        FROM primeira p JOIN {S}.eonet_evento_categoria c USING (evento_id) JOIN {S}.eonet_eventos e USING (evento_id)
        WHERE p.n = 1)
    SELECT lat_ponto, lon_ponto, date_sub(min(primeira_data), {antes}) AS inicio, max(data_ultima_observacao) AS fim,
           CAST(count(DISTINCT evento_id) AS INT) AS eventos, array_join(array_sort(collect_set(categoria_id)), ',') AS categorias,
           min(recorte) AS recorte, current_timestamp() AS _atualizado_em
    FROM ev WHERE recorte IS NOT NULL GROUP BY lat_ponto, lon_ponto""")  # um ponto pode ter eventos de mais de uma categoria
print("lista montada")  # conferência

# COMMAND ----------

# DBTITLE 1,Conferência (só leitura)
display(spark.sql(f"""
    SELECT coalesce(recorte, 'TOTAL') AS grupo, count(*) AS pontos, sum(eventos) AS eventos, min(inicio) AS inicio_min, max(fim) AS fim_max,
           round(avg(datediff(fim, inicio)), 0) AS dias_medios
    FROM {S}.power_pontos_alvo GROUP BY GROUPING SETS ((recorte), ()) ORDER BY grupo"""))  # esperado: cerca de 1.370 pontos no total