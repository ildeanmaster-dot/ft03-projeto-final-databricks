# Arquitetura

> Atualizado em 14/12/2026

## Visão geral do medalhão
Fluxo dos dados das APIs até o painel, dentro do Unity Catalog.

```mermaid
flowchart TB
  subgraph APIs[APIs REST]
    E[NASA EONET v3<br/>events, categories, sources]
    P[NASA POWER<br/>daily/point]
    W[World Bank v2<br/>country, indicator]
    N[Natural Earth<br/>GeoJSON de países]
  end
  subgraph UC[Unity Catalog: catálogo do ambiente]
    L[(landing.raw<br/>volume JSON<br/>entidade/ano/mes/dia)]
    B[bronze.*<br/>Delta + metadados]
    S[silver.*<br/>tipado, explode, dedup, MERGE]
    G[gold.*<br/>estrela + agregados]
    C[controle.watermark<br/>controle.execucoes<br/>controle.arquivos<br/>controle.validacoes]
  end
  E & W & N -->|01_ingestao_api<br/>retry, janela, watermark| L
  S -->|pontos e dias dos eventos| P
  P -->|01_ingestao_api fonte=power| L
  L -->|02_bronze| B -->|03_silver_*| S -->|04_gold| G
  C -.->|janela incremental| E
  G --> D[Painel AI/BI e Genie Agent]
```

## Job (Lakeflow Jobs, 20 tarefas)
Desenho de `resources/job_radar.yml`. Cada tarefa recebe os parâmetros por `base_parameters` (o catálogo vem do target do bundle).

```mermaid
flowchart TB
  setup --> ie[ingestao_eonet] --> be[bronze_eonet] --> se[silver_eonet]
  setup --> iw[ingestao_world_bank] --> bw[bronze_world_bank] --> sw[silver_world_bank]
  setup --> ir[ingestao_referencia] --> br[bronze_referencia] --> sr[silver_referencia]
  sw --> sr
  se --> op[silver_ordem_poligonos]
  sr --> op
  op --> ep[silver_evento_pais]
  op --> pp[silver_pontos_power] --> ip[ingestao_power] --> bp[bronze_power] --> sp[silver_power]
  sp --> gold
  sw --> gold
  ep --> gold
  gold --> fm[funcoes_mcp]
  gold --> md[manutencao_delta]
  fm --> val[validacao]
  md --> val
```
- O mesmo notebook de ingestão (`01_ingestao_api`) e o mesmo de Bronze (`02_bronze`) servem às quatro fontes pelo widget `fonte`.
- A ingestão do POWER depende da Silver de eventos: só pede clima para pontos ainda não pedidos.
- Os ramos do EONET, do World Bank e da referência rodam em paralelo depois do `setup`.
- O `06_validacao` é a última tarefa e falha o Job se uma regra crítica quebrar.

## Ambientes e esteira (ADR-013)
Um workspace, três catálogos; QA e prod só pela esteira do GitHub.

```mermaid
flowchart LR
  PC["PC: bundle deploy -t dev<br/>catálogo ft03_dev"] --> PR["pull request<br/>CI: pytest + bundle validate"]
  PR --> M["merge em main"]
  M --> QA["CD: deploy e Job em QA<br/>catálogo ft03_qa"]
  QA --> AP{"aprovação manual"}
  AP --> PROD["CD: deploy em prod<br/>catálogo ft03_final"]
```

## Princípios
1. Landing nunca é apagada: é a trilha de auditoria, e o reprocessamento parte dela sem chamar a API de novo.
2. Bronze só acrescenta (append) e guarda de qual arquivo veio cada linha.
3. Silver é idempotente: MERGE por chave de negócio, só atualiza com lote igual ou mais novo.
4. Gold é recriada a partir da Silver a cada execução; o Delta guarda a versão anterior (Time Travel).
5. Tudo com nome totalmente qualificado `catalogo.schema.objeto`, catálogo vindo de parâmetro.
6. Nada de inferência: país, categoria e magnitude vêm da fonte ou de regra documentada.