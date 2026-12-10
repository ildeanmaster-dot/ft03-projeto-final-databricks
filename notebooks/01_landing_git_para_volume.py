# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 01 Landing: Git folder para o volume
# MAGIC **O que faz:** copia os lotes extraídos no PC (pasta `dados/landing` da Git folder) para o volume `landing.raw`, conferindo o sha256 de cada arquivo.
# MAGIC **Por quê:** o DNS do serverless da Free Edition bloqueia o BCB (ADR-008); a extração roda no PC e os arquivos chegam pelo Git (ADR-009).
# MAGIC **Resultado esperado:** só lotes novos são copiados; rodar de novo copia 0 arquivos.

# COMMAND ----------

# DBTITLE 1,Parâmetros
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
catalogo = dbutils.widgets.get("catalogo")  # valor recebido do Job ou digitado

# COMMAND ----------

# DBTITLE 1,Localizar a pasta dados/landing dentro da Git folder
import json  # leitura dos manifestos
from pathlib import Path  # caminhos
caminho_nb = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()  # caminho deste notebook no workspace
raiz_git = Path("/Workspace" + caminho_nb).parent.parent  # sobe de notebooks/ para a raiz do repositório
origem = raiz_git / "dados" / "landing"  # landing versionada no Git
destino = Path(f"/Volumes/{catalogo}/landing/raw")  # volume do Unity Catalog
print("Origem:", origem.relative_to(raiz_git), "| Destino:", destino)  # mostra sem expor o caminho pessoal

# COMMAND ----------

# DBTITLE 1,Escolher só os lotes ainda não copiados
manifestos = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((origem / "_manifestos").glob("*.json"))}  # todos os lotes no Git
ja_copiados = {r.lote_id for r in spark.table(f"{catalogo}.controle.lotes").select("lote_id").collect()}  # lotes já registrados
novos = {k: m for k, m in manifestos.items() if m["status"] == "sucesso" and k not in ja_copiados}  # só sucesso e novo
print(f"Lotes no Git: {len(manifestos)} | já copiados: {len(ja_copiados)} | a copiar: {len(novos)}")

# COMMAND ----------

# DBTITLE 1,Copiar e conferir sha256
import hashlib  # hash para conferir a cópia
import shutil  # cópia de arquivo
from datetime import datetime, timezone  # horário da cópia
registros = []  # linhas para controle.lotes
for lote_id, m in novos.items():  # cada lote novo
    n = 0  # arquivos copiados no lote
    for entidade, info in m["entidades"].items():
        for arq in info["arquivos"]:
            src, dst = origem / arq["caminho"], destino / arq["caminho"]  # mesmo caminho relativo dos dois lados
            dst.parent.mkdir(parents=True, exist_ok=True)  # cria entidade/ano=/mes=/dia=
            shutil.copyfile(src, dst)  # copia
            if hashlib.sha256(dst.read_bytes()).hexdigest() != arq["sha256"]:
                raise ValueError(f"sha256 diferente em {arq['caminho']}")  # arquivo corrompido: para o Job
            n += 1
    registros.append((lote_id, datetime.fromisoformat(m["extraido_em_utc"]), datetime.now(timezone.utc), n, json.dumps(m)))
if registros:
    spark.createDataFrame(registros, "lote_id string, extraido_em_utc timestamp, copiado_em_utc timestamp, arquivos int, manifesto string") \
        .write.mode("append").saveAsTable(f"{catalogo}.controle.lotes")  # registra só depois de copiar tudo
print(f"Copiados {sum(r[3] for r in registros)} arquivos de {len(registros)} lote(s)")
dbutils.jobs.taskValues.set("lotes_novos", [r[0] for r in registros])  # a Bronze lê só estes lotes