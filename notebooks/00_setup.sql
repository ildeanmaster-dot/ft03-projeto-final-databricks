-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 00 Setup do Unity Catalog
-- MAGIC **O que faz:** cria catálogo, schemas, volume da landing e as tabelas de controle da ingestão.
-- MAGIC **Por quê:** todos os objetos seguem catalogo.schema.objeto; rodar de novo não muda nada (IF NOT EXISTS).
-- MAGIC **Atenção:** comentário só em linha própria, antes do comando; comentário depois do último `;` vira comando vazio e dá PARSE_EMPTY_STATEMENT (OB-21).
-- MAGIC **Resultado esperado:** catálogo com os schemas landing, bronze, silver, gold e controle, o volume landing.raw e 3 tabelas em controle.

-- COMMAND ----------

-- DBTITLE 1,Parâmetro do catálogo
-- Widget com o nome do catálogo de todo o projeto
CREATE WIDGET TEXT catalogo DEFAULT 'ft03_final'

-- COMMAND ----------

-- DBTITLE 1,Catálogo e schemas da arquitetura medalhão
-- Catálogo do projeto (nome vem do widget)
CREATE CATALOG IF NOT EXISTS IDENTIFIER(:catalogo) COMMENT 'Projeto final FT03: Radar de eventos naturais (NASA EONET, NASA POWER, World Bank)';

-- Schema landing: guarda o volume com os JSON brutos
CREATE SCHEMA IF NOT EXISTS IDENTIFIER(:catalogo || '.landing') COMMENT 'Arquivos JSON brutos das APIs';

-- Schema bronze: dado bruto em Delta
CREATE SCHEMA IF NOT EXISTS IDENTIFIER(:catalogo || '.bronze') COMMENT 'Dados brutos em Delta com metadados de auditoria';

-- Schema silver: dado tratado
CREATE SCHEMA IF NOT EXISTS IDENTIFIER(:catalogo || '.silver') COMMENT 'Dados tipados, desaninhados, deduplicados e com upsert';

-- Schema gold: modelo de consumo
CREATE SCHEMA IF NOT EXISTS IDENTIFIER(:catalogo || '.gold') COMMENT 'Modelo dimensional pronto para consumo';

-- Schema controle: watermark e auditoria
CREATE SCHEMA IF NOT EXISTS IDENTIFIER(:catalogo || '.controle') COMMENT 'Watermark, chamadas HTTP e arquivos gravados'

-- COMMAND ----------

-- DBTITLE 1,Volume da landing
-- Volume onde a ingestão grava os JSON
CREATE VOLUME IF NOT EXISTS IDENTIFIER(:catalogo || '.landing.raw') COMMENT 'JSON das APIs por entidade/ano/mes/dia de extração'

-- COMMAND ----------

-- DBTITLE 1,Tabelas de controle da ingestão
-- Watermark: de onde a próxima carga incremental começa
CREATE TABLE IF NOT EXISTS IDENTIFIER(:catalogo || '.controle.watermark') (
  entidade STRING COMMENT 'Entidade com carga incremental (ex.: eonet_eventos)',
  ultima_data DATE COMMENT 'Último dia carregado com sucesso até a Silver',
  atualizado_em TIMESTAMP COMMENT 'Quando a watermark foi gravada (UTC)'
) COMMENT 'Uma linha por entidade: de onde a próxima carga incremental começa';

-- Auditoria: uma linha por chamada HTTP
CREATE TABLE IF NOT EXISTS IDENTIFIER(:catalogo || '.controle.execucoes') (
  lote_id STRING COMMENT 'Identificador do lote (AAAAMMDDTHHMMSSZ da extração)',
  fonte STRING COMMENT 'eonet, power ou world_bank',
  url STRING COMMENT 'Endereço chamado, sem credencial',
  params STRING COMMENT 'Parâmetros da chamada em JSON',
  status INT COMMENT 'Status HTTP (nulo em falha de rede)',
  tentativa INT COMMENT 'Número da tentativa (1 = primeira)',
  segundos DOUBLE COMMENT 'Duração da chamada',
  bytes BIGINT COMMENT 'Tamanho da resposta',
  erro STRING COMMENT 'Tipo do erro quando houve (ex.: ReadTimeout, corpo_nao_json)',
  registrado_em TIMESTAMP COMMENT 'Quando a linha foi gravada (UTC)'
) COMMENT 'Uma linha por chamada HTTP, inclusive as repetidas: trilha de auditoria da ingestão';

-- Arquivos: uma linha por JSON gravado na landing
CREATE TABLE IF NOT EXISTS IDENTIFIER(:catalogo || '.controle.arquivos') (
  lote_id STRING COMMENT 'Identificador do lote',
  fonte STRING COMMENT 'eonet, power, world_bank ou referencia',
  entidade STRING COMMENT 'Pasta da entidade na landing',
  arquivo STRING COMMENT 'Caminho completo do JSON no volume',
  bytes BIGINT COMMENT 'Tamanho do arquivo',
  sha256 STRING COMMENT 'Hash do arquivo, para conferir que ninguém mexeu',
  registrado_em TIMESTAMP COMMENT 'Quando o arquivo foi gravado (UTC)'
) COMMENT 'Uma linha por arquivo gravado na landing: a Bronze lê só os lotes novos'