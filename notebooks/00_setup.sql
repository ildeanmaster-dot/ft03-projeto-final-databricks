-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 00 Setup do Unity Catalog
-- MAGIC **O que faz:** cria catálogo, schemas, volume da landing e tabela de controle de lotes.
-- MAGIC **Por quê:** todos os objetos seguem catalogo.schema.objeto; rodar de novo não muda nada (IF NOT EXISTS).
-- MAGIC **Resultado esperado:** catálogo com os schemas landing, bronze, silver, gold e controle.

-- COMMAND ----------

-- DBTITLE 1,Parâmetro do catálogo
CREATE WIDGET TEXT catalogo DEFAULT 'ft03_final'; -- catálogo de todo o projeto

-- COMMAND ----------

-- DBTITLE 1,Catálogo e schemas da arquitetura medalhão
CREATE CATALOG IF NOT EXISTS IDENTIFIER(:catalogo) COMMENT 'Projeto final FT03: pipeline do Banco Central'; -- catálogo do projeto
CREATE SCHEMA IF NOT EXISTS IDENTIFIER(:catalogo || '.landing') COMMENT 'Arquivos JSON brutos da API'; -- volume da landing
CREATE SCHEMA IF NOT EXISTS IDENTIFIER(:catalogo || '.bronze') COMMENT 'Dados brutos em Delta com metadados de auditoria'; -- bronze
CREATE SCHEMA IF NOT EXISTS IDENTIFIER(:catalogo || '.silver') COMMENT 'Dados tipados, deduplicados e com upsert'; -- silver
CREATE SCHEMA IF NOT EXISTS IDENTIFIER(:catalogo || '.gold') COMMENT 'Modelo dimensional pronto para consumo'; -- gold
CREATE SCHEMA IF NOT EXISTS IDENTIFIER(:catalogo || '.controle') COMMENT 'Controle de lotes e execuções'; -- controle

-- COMMAND ----------

-- DBTITLE 1,Volume da landing e tabela de lotes
CREATE VOLUME IF NOT EXISTS IDENTIFIER(:catalogo || '.landing.raw') COMMENT 'JSON da API por entidade/ano/mes/dia de extração'; -- landing
CREATE TABLE IF NOT EXISTS IDENTIFIER(:catalogo || '.controle.lotes') (
  lote_id STRING COMMENT 'Identificador do lote (AAAAMMDDTHHMMSSZ da extração)',
  extraido_em_utc TIMESTAMP COMMENT 'Momento da extração no PC',
  copiado_em_utc TIMESTAMP COMMENT 'Momento da cópia da Git folder para o volume',
  arquivos INT COMMENT 'Arquivos copiados e conferidos por sha256',
  manifesto STRING COMMENT 'Manifesto do lote em JSON'
) COMMENT 'Um registro por lote copiado para a landing: evita copiar o mesmo lote duas vezes'; -- controle de idempotência