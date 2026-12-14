# FT03 Projeto Final: Radar de eventos naturais no Databricks

Pipeline de dados ponta a ponta no Databricks Free Edition (serverless): ingestão resiliente de três APIs REST dentro do Databricks, arquitetura medalhão (Landing, Bronze, Silver, Gold) no Unity Catalog com Delta Lake, qualidade de dados, orquestração por um Lakeflow Job de 20 tarefas, um painel AI/BI com Genie Agent para perguntas em português e uma esteira de CI/CD com ambientes dev, QA e prod.

| Item | Valor |
|---|---|
| Trilha | Fast Track 03, Engenharia de Dados |
| Ambiente | Databricks Free Edition (serverless) |
| Catálogo | `ft03_final` em prod (schemas `landing`, `bronze`, `silver`, `gold`, `controle`); `ft03_dev` e `ft03_qa` nos outros ambientes |
| Situação | Requisitos obrigatórios atendidos e conferidos no workspace em 14/12/2026 ([matriz](docs/01-negocio/requisitos.md)); Job de 20 tarefas com sucesso em dev e QA (13/12/2026) |

## 1. Problema de negócio

Eventos naturais (incêndios, tempestades, enchentes, vulcões, gelo marinho) acontecem o tempo todo, mas os dados ficam espalhados: a NASA registra o evento, outra base da NASA registra o clima do local e o Banco Mundial registra a população do país. O projeto junta as três fontes para responder:

| # | Pergunta | Tabela Gold |
|---|---|---|
| PN-01 | Quantos eventos começam e terminam por categoria e por mês? | `agg_eventos_categoria_mes` |
| PN-02 | Quanto tempo cada categoria fica ativa e quais eventos duraram mais? | `fato_evento` |
| PN-03 | Nos dias do evento, o clima no local foi diferente dos 30 dias anteriores? | `agg_anomalia_clima_evento` |
| PN-04 | Quais países concentram mais eventos por milhão de habitantes, por faixa de renda? | `agg_eventos_pais_ano`, `dim_pais` |
| PN-05 | Quais tempestades tiveram maior magnitude registrada? | `fato_evento_observacao` |
| PN-06 | Quais eventos estão abertos agora e há quantos dias? | `fato_evento` |

As respostas estão nas últimas células do notebook `04_gold` e no painel AI/BI (seção 7).

## 2. APIs e endpoints

| Fonte | Endpoints | Recorte e paginação |
|---|---|---|
| NASA EONET v3 | `/events` (`status=all`), `/categories`, `/sources` | janelas de datas (`start`, `end`); incremental pela watermark |
| NASA POWER | `/api/temporal/daily/point` (6 parâmetros diários) | um ponto por chamada, período do evento mais 30 dias antes; só pontos ainda não pedidos |
| World Bank v2 | `/country`, `/country/all/indicator/{SP.POP.TOTL, NY.GDP.PCAP.CD}` | paginação `page` até `pages`, com conferência do total do cabeçalho |
| Natural Earth | GeoJSON de fronteiras de países (raw.githubusercontent.com) | arquivo único, referência estática |

Resiliência (`src/ft03/http_client.py`): tempo limite em toda chamada; repetição com espera exponencial e variação aleatória para 429, 5xx, falha de conexão e resposta 200 que não é JSON; erro 4xx falha na hora. Cada chamada vira uma linha em `controle.execucoes` (status, tentativa, segundos, bytes, erro).

Por que essas APIs: a Free Edition só libera alguns domínios na saída para a internet; elas foram testadas no próprio workspace (notebooks `00` a `00e`, ADR-010 e ADR-011).

## 3. Arquitetura medalhão

```mermaid
flowchart LR
  A[NASA EONET] --> L
  B[NASA POWER] --> L
  C[World Bank] --> L
  D[Natural Earth] --> L
  L["Landing<br/>volume landing.raw<br/>entidade/ano/mes/dia, JSON cru"] --> BR["Bronze<br/>Delta append<br/>_lote_id, _arquivo_origem, _ingestao_ts"]
  BR --> S["Silver<br/>tipada, explodida, deduplicada<br/>MERGE por chave"]
  S --> G["Gold<br/>estrela + agregados<br/>PN-01 a PN-06"]
  S -.-> W[(controle.watermark)]
  W -.-> L
```

| Camada | O que faz | Notebooks |
|---|---|---|
| Landing | grava o JSON exatamente como veio, em `/Volumes/ft03_final/landing/raw/<entidade>/<ano>/<mes>/<dia>/` | `01_ingestao_api` (e `01a` a `01d` para rodar à mão) |
| Bronze | lê só arquivos novos, com schema explícito e metadados de auditoria | `02_bronze` |
| Silver | tipagem, correção da ordem lat/lon dos polígonos (D-15), `explode` do JSON aninhado, deduplicação pelo lote mais recente, `MERGE`; linhas inválidas vão para tabelas `_rejeitadas` | `03_silver_*` |
| Gold | modelo em estrela, comentário em cada coluna | `04_gold` |
| Manutenção | `OPTIMIZE`, `VACUUM` (168 h), `DESCRIBE HISTORY` e Time Travel | `05_manutencao_delta` |
| Qualidade | 11 regras e reconciliação entre camadas; falha o Job se uma regra crítica quebrar | `06_validacao` |

Ligação evento x país (ADR-012): `st_contains` entre o ponto da 1ª observação e os polígonos do Natural Earth.

Ordem das coordenadas (D-15): parte dos polígonos de enchente do EONET vem como [latitude, longitude]. O `03_silver_ordem_poligonos` testa as duas ordens com `st_intersects` contra o país citado no título e fica com a que casa; sem confirmação, a geometria vai para as rejeitadas.

## 4. Modelo da Gold

```mermaid
erDiagram
  dim_categoria ||--o{ ponte_evento_categoria : categoria
  fato_evento ||--o{ ponte_evento_categoria : evento
  dim_fonte ||--o{ ponte_evento_fonte : fonte
  fato_evento ||--o{ ponte_evento_fonte : evento
  fato_evento ||--o{ fato_evento_observacao : evento
  dim_calendario ||--o{ fato_evento_observacao : data
  dim_pais ||--o{ fato_evento : pais
  dim_pais ||--o{ fato_indicador_pais : pais
  dim_calendario ||--o{ fato_clima_ponto_dia : data
```

Grão e colunas: [modelo-gold.md](docs/02-arquitetura/modelo-gold.md) e [dicionario-gold.md](docs/04-dados/dicionario-gold.md).

Volumes em prod conferidos em 14/12/2026: 18.912 eventos, 23.841 observações, 139.314 linhas de clima diário (1.351 pontos), 2.387 linhas de indicador por país e ano, 177 países.

## 5. Como executar

Pré-requisitos: workspace Databricks (Free Edition serve) e este repositório.

### Caminho recomendado: bundle (Job e painel publicados de uma vez)
1. No PC, com a [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/) e um perfil autenticado: `databricks bundle deploy -t dev -p <perfil>`.
2. Rode o Job publicado: `databricks bundle run job_radar -t dev -p <perfil>`. As 20 tarefas criam o catálogo `ft03_dev`, fazem a carga e validam (dev usa recorte pequeno: eventos desde 01/11/2026 e 20 pontos do POWER por execução).
3. QA e prod são publicados só pela esteira do GitHub (seção 6).

### Caminho manual: Git folder e notebooks
1. Em **Workspace**, crie uma Git folder a partir deste repositório.
2. Rode `notebooks/00_setup` (cria catálogo, schemas, volume e tabelas de controle).
3. Carga inicial, nesta ordem: `01a_ingestao_eonet`, `01b_ingestao_world_bank`, `01c_ingestao_referencia`, `02_bronze`, `03_silver_eonet`, `03_silver_world_bank`, `03_silver_referencia`, `03_silver_ordem_poligonos`, `03_silver_evento_pais`, `03_silver_pontos_power`.
4. POWER: repita `01d_ingestao_power`, `02_bronze` e `03_silver_power` até o `01d` pedir 0 pontos (200 pontos por rodada).
5. Rode `04_gold`, `09_funcoes_mcp`, `05_manutencao_delta` e `06_validacao`.
6. Opcional (RF-18): `08a_painel_e_genie_executar` cria o Genie Agent ([dashboard-e-genie.md](docs/05-operacao/dashboard-e-genie.md)).

Não rodar: `07_criar_job` e `07a_criar_job_executar` (legados: criavam o Job antes do bundle) e `08b_diagnostico_painel` (ferramenta de diagnóstico). Os notebooks `00` a `00e` são os testes de rede e de formato das APIs feitos antes do código.

Parâmetros (widgets): `catalogo`, `fonte`, `data_inicio`, `data_fim`, `modo_carga` (`incremental` ou `reprocessar`), `max_pontos_power`, `retencao_horas`. Detalhes em [parametros.md](docs/05-operacao/parametros.md) e [job.md](docs/05-operacao/job.md).

Testes locais: `pip install -r requirements.txt` e `pytest`. Os testes da Silver precisam de `pyspark` e `delta-spark` instalados; sem eles, são pulados.

## 6. CI/CD e ambientes

Um workspace, três ambientes separados por catálogo ([ADR-013](docs/02-arquitetura/adr/ADR-013-ambientes-por-catalogo.md), [cicd.md](docs/05-operacao/cicd.md)):

| Ambiente | Catálogo | Quem publica |
|---|---|---|
| dev | `ft03_dev` | o desenvolvedor, pela CLI (`-t dev`) |
| QA | `ft03_qa` | GitHub Actions a cada merge em `main`; roda o Job inteiro e o `06_validacao` é o portão |
| prod | `ft03_final` | GitHub Actions depois da aprovação manual no Environment `prod` |

```mermaid
flowchart LR
  PC["PC: deploy em dev"] --> PR["pull request<br/>CI: pytest + bundle validate"]
  PR --> M["merge em main"]
  M --> QA["CD: deploy e Job em QA"]
  QA --> AP{"aprovação de prod"}
  AP --> PROD["CD: deploy em prod"]
```

## 7. Painel AI/BI e Genie Agent (opcional)

Painel versionado em `dashboards/radar_eventos_naturais.lvdash.json` (Git folder), com 4 páginas, cada uma para uma decisão:

| Página | Decisão | Conteúdo |
|---|---|---|
| Visão geral | quanto está acontecendo e onde | 6 indicadores, PN-01 por mês e categoria, PN-06 abertos, mapa da primeira observação de cada evento |
| Situação atual | o que está aberto agora e há quanto tempo | PN-06 dias abertos e lista dos eventos abertos com país |
| Clima e países | impacto por habitante e mudança de clima no evento | PN-02, PN-03, PN-04 |
| Tempestades e qualidade | tempestades mais fortes e confiança no dado | PN-05 e resultado do `06_validacao` |

O botão **Ask Genie** do painel usa o Genie Agent do projeto (criado pelo `08_painel_e_genie`), com as tabelas da Gold, instruções em português e perguntas de exemplo.

![Painel: visão geral](evidencias/painel_visao_geral.png)

## 8. Evidências

Execução de prod de 14/12/2026, das 10h04 às 10h15 (11 min 19 s), com as 20 tarefas concluídas com sucesso.

DAG do Job:

![DAG do Job](evidencias/job_dag.png)

Linha do tempo da execução:

![Execução do Job concluída](evidencias/job_execucao_timeline.png)

Lista de tarefas com duração e dependências (duas partes):

![Tarefas da execução, parte 1](evidencias/job_execucao_lista.png)

![Tarefas da execução, parte 2](evidencias/job_execucao_lista_2.png)

A mesma versão de 20 tarefas também rodou com sucesso em dev e em QA em 13/12/2026 (cerca de 11 min cada), publicada pelo bundle (seção 6).

## 9. Onde está cada coisa

```
.
├── notebooks/            # 00 a 09, um por etapa (07 e 07a legados)
├── src/ft03/             # código Python testável (HTTP, fontes, Landing, regras da Silver, MERGE)
├── tests/                # pytest das regras e do cliente HTTP
├── databricks.yml        # bundle ft03_radar com os targets dev, qa e prod
├── resources/            # Job (20 tarefas), painel e App do bundle
├── .github/workflows/    # CI (pull request) e CD (merge em main)
├── dashboards/           # painel AI/BI versionado (.lvdash.json)
├── apps/radar/           # Databricks App Radar (Streamlit, só em dev)
├── evidencias/           # prints do Job e do painel
├── portal/               # portal de gestão gerado dos documentos (abre offline)
└── docs/
    ├── 00-gestao/        # plano, cronograma, estado, decisões, débito técnico, lições (OB-01 em diante)
    ├── 01-negocio/       # visão, requisitos com evidência, perguntas de negócio
    ├── 02-arquitetura/   # arquitetura, modelo da Gold, ADR-001 a ADR-013
    ├── 03-fontes/        # documentação de cada API e estratégia incremental
    ├── 04-dados/         # dicionários por camada e regras de qualidade
    ├── 05-operacao/      # Job, CI/CD, parâmetros, runbook, painel e integrações
    └── 06-apresentacao/  # roteiro técnico
```

O portal de gestão (`portal/index.html`) junta requisitos com evidência, estado, cronograma, pendências e todos os documentos numa página que abre sem servidor; regerar com `python portal/gerar_portal.py`.
