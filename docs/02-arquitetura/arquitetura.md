# Arquitetura

```mermaid
flowchart LR
  subgraph APIs[APIs REST]
    E[NASA EONET v3<br/>events, categories, sources]
    P[NASA POWER<br/>daily/point]
    W[World Bank v2<br/>country, indicator]
    N[Natural Earth<br/>GeoJSON de países]
  end
  subgraph UC[Unity Catalog: ft03_final]
    L[(landing.raw<br/>volume JSON<br/>fonte_entidade/ano/mes/dia)]
    B[bronze.*<br/>Delta + metadados]
    S[silver.*<br/>tipado, explode, dedup, MERGE]
    G[gold.*<br/>estrela + agregados]
    C[controle.watermark<br/>controle.execucoes]
  end
  E & W & N -->|01_ingestao_api<br/>retry, janela, watermark| L
  S -->|pontos e dias dos eventos| P
  P -->|01_ingestao_api fonte=power| L
  L -->|02_bronze| B -->|03_silver| S -->|04_gold| G
  C -.->|janela incremental| E
  G --> D[AI/BI Dashboard]
```

## Job (Lakeflow Jobs)
```mermaid
flowchart LR
  T0[setup] --> T1[ingestao_eonet] --> T2[bronze_eonet] --> T3[silver_eonet] --> T4[ingestao_power] --> T5[bronze_power] --> T6[silver_power] --> T9[gold]
  T0 --> T7[ingestao_world_bank] --> T8[bronze_silver_world_bank] --> T9
  T9 --> T10[manutencao_delta] --> T11[validacao]
```
- Parâmetros no nível do Job (`catalogo`, `data_inicio`, `data_fim`, `modo_carga`, `max_pontos_power`) chegam aos widgets de cada notebook.
- O mesmo notebook de ingestão e o mesmo de Bronze servem às três fontes pelo widget `fonte`.
- A ingestão do POWER depende da Silver de eventos: ela só pede clima para pontos e dias de eventos novos ou ainda abertos.
- O ramo do World Bank roda em paralelo ao do EONET. A Free Edition permite 5 tarefas simultâneas.

## Princípios
1. Landing nunca é apagada: é a trilha de auditoria, e o reprocessamento parte dela sem chamar a API de novo.
2. Bronze só acrescenta (append) e guarda de qual arquivo veio cada linha.
3. Silver é idempotente: MERGE por chave de negócio.
4. Gold é recriada a partir da Silver ou atualizada por MERGE nos fatos.
5. Tudo com nome totalmente qualificado `catalogo.schema.objeto`, catálogo vindo de parâmetro.
6. Nada de inferência: país, categoria e magnitude vêm da fonte ou de regra documentada.
