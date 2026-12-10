# Arquitetura

```mermaid
flowchart LR
  subgraph API[API REST do BCB]
    A1[PTAX Moedas]
    A2[PTAX CotacaoMoedaPeriodo]
    A3[Focus ExpectativasMercadoAnuais]
    A4[SGS series]
  end
  subgraph UC[Unity Catalog: ft03_final]
    L[(landing.raw<br/>volume JSON<br/>entidade/ano/mes/dia)]
    B[bronze.*<br/>Delta + metadados]
    S[silver.*<br/>tipado, dedup, MERGE]
    G[gold.*<br/>estrela + agregados]
    C[controle.watermark<br/>controle.execucoes]
  end
  API -->|extração no PC: src/ft03<br/>retry, paginação, watermark| GIT[(GitHub<br/>dados/landing + manifestos)]
  GIT -->|Pull na Git folder<br/>01_landing_git_para_volume<br/>confere sha256| L
  L -->|02_bronze| B --> |03_silver| S --> |04_gold| G
  C -.-> |janela incremental| API
  G --> D[AI/BI Dashboard]
```

## Job (Lakeflow Jobs)
```mermaid
flowchart LR
  T0[setup] --> T1[landing_git_para_volume] --> T2[bronze] --> T3[silver] --> T4[gold] --> T5[manutencao_delta] --> T6[validacao]
```
Parâmetros no nível do Job (`data_inicio`, `data_fim`, `modo_carga` = incremental ou reprocessar, `catalogo`) chegam aos widgets de cada notebook. A extração roda fora do Job, no PC, porque o DNS do serverless bloqueia o BCB (ADR-008).

## Princípios
1. Landing nunca é apagada: é a trilha de auditoria (reprocessamento parte dela, sem chamar a API de novo).
2. Bronze só acrescenta (append) e guarda de qual arquivo veio cada linha.
3. Silver é idempotente: MERGE por chave de negócio.
4. Gold é recriada a partir da Silver (pequena) ou atualizada por MERGE nos fatos.
5. Tudo com nome totalmente qualificado `catalogo.schema.objeto`, catálogo vindo de parâmetro.
