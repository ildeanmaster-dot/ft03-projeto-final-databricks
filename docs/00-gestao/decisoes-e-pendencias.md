# Decisões e pendências

> Atualizado em 14/12/2026

## 1. Decisões
| # | Decisão | Data | Situação | Origem |
|---|---|---|---|---|
| D-01 | Nível alvo Pleno | 09/12/2026 | Vigente | coordenação do projeto |
| D-02 | Projeto novo, sem alterar os repositórios já entregues (energia-clima e sismos-clima) | 09/12/2026 | Vigente | regra do Freitas |
| D-03 | API do Banco Central (ADR-001). **Substituída pela D-10 em 10/12/2026** | 09/12/2026 | Substituída | Freitas, cartão de decisão |
| D-04 | Conta Databricks: Free Edition | 09/12/2026 | Vigente | Freitas |
| D-05 | GitHub: conta ildeanmaster-dot; push sai do Windows do Freitas | 09/12/2026 | Vigente | Freitas |
| D-06 | Pasta local: D:\Portifolio\FT03ProjetoFinalDatabricks | 09/12/2026 | Vigente | Freitas |
| D-07 | Repositório público novo `ildeanmaster-dot/ft03-projeto-final-databricks` | 09/12/2026 | Vigente | Freitas, cartão de decisão |
| D-08 | Extração do BCB no PC (ADR-008). **Revogada pela D-11 em 10/12/2026** | 09/12/2026 | Revogada | Freitas, cartão de decisão |
| D-09 | Landing pelo Git (ADR-009). **Revogada pela D-11 em 10/12/2026** | 09/12/2026 | Revogada | Freitas |
| D-10 | Tema Radar de eventos naturais: NASA EONET + NASA POWER + World Bank (ADR-010) | 10/12/2026 | Vigente | Freitas, cartão de decisão |
| D-11 | A API é livre e a ingestão roda dentro do Databricks (ADR-011) | 10/12/2026 | Vigente | Freitas |
| D-12 | Uma skill de documentação por API (World Bank, Open-Meteo, USGS, NASA EONET, NASA POWER) para validar e testar | 10/12/2026 | Vigente | Freitas |
| D-13 | ADR-012 aceita: país do evento pelo polígono do Natural Earth com `st_contains`; ponto fora de qualquer polígono fica Sem país | 10/12/2026 | Vigente | Freitas |
| D-14 | Recorte do POWER para a PN-03: 1ª observação de cada evento de tempestades, gelo, enchentes e vulcões, mais amostra fixa de incêndios por hash do evento (fração 0,017, cerca de 300 eventos; ajustada de 0,05 na OB-29). Cerca de 1.380 pontos em vez de 11.397 | 10/12/2026 | Vigente | Freitas |
| D-15 | Polígonos de enchente com latitude e longitude trocadas: testar as duas ordens com `st_intersects` contra os países citados no título (`Flood in <país> <id>`, nomes do Natural Earth) e ficar com a que casa; a ordem da fonte vence se as duas casarem; sem confirmação, a geometria vai para as rejeitadas (notebook `03_silver_ordem_poligonos`, OB-36) | 12/12/2026 | Vigente | Freitas, cartão de decisão |
| D-16 | ADR-013 aceita: ambientes dev, QA e prod por catálogo no mesmo workspace, publicados por bundle; CI e CD no GitHub Actions com aprovação manual de prod | 12/12/2026 | Vigente | Freitas |
| D-17 | Prod é o catálogo `ft03_final` (painel, Genie e apresentação continuam nele); dev em `ft03_dev`, QA em `ft03_qa` | 12/12/2026 | Vigente | Freitas (ADR-013) |
| D-18 | Job e painel de prod vinculados ao bundle com `bundle deployment bind` (mesmo id e link); `07_criar_job` vira legado; `08`/`08a` só cuidam do Genie | 13/12/2026 | Vigente | Freitas |
| D-19 | App Radar de prod adiado: o app existe só em dev; bloco de prod comentado em `resources/app_radar.yml` | 13/12/2026 | Substituída em 14/12/2026 pela D-21 | Freitas |
| D-20 | QA e prod só pela esteira do GitHub; do PC, só deploy em dev | 13/12/2026 | Vigente | Freitas (ciclo dev, pull request, merge, aprovação) |
| D-21 | App Radar de prod (`ft03-radar`, lê `ft03_final`) criado pela esteira: bloco de prod ativo em `resources/app_radar.yml` e o CD inicia o app depois do deploy de prod | 14/12/2026 | Vigente | Freitas |
| D-22 | Booleanos da Gold mantêm o nome atual (`aberto`), sem o prefixo `eh_` da BP-06: o nome é usado no painel, no Genie, nas funções do MCP, no App e no `06_validacao` | 14/12/2026 | Proposta (aguarda o Freitas) | Claude, com base na contagem de usos |

## 2. Pendências abertas
| # | Pendência | Bloqueia | Com quem | Desde |
|---|---|---|---|---|
| P-15 | Genie Agent por ambiente: hoje o `overrideId` é fixo e os painéis de dev e QA abrem o Genie de prod (aberta) | nada da entrega (só prod é apresentado) | Freitas | 13/12/2026 |
| P-16 | Despausar a agenda de prod (6h), pesando a cota diária (aberta; agenda pausada) | carga diária automática em prod | Freitas | 13/12/2026 |
| P-17 | Renovar o PAT do segredo `DATABRICKS_TOKEN` (30 dias, criado em 13/12/2026) (aberta; vence por volta de 12/01/2027 (A validar a data exata no workspace)) | CI e CD depois de cerca de 12/01/2027 | Freitas | 13/12/2026 |
| P-18 | Atualizar `actions/checkout` (aviso de Node 20) e fixar a versão de `databricks/setup-cli` (resolvida em 14/12/2026: `checkout@v7` e `setup-cli@v1.31.0`, MLH-05) | nada da entrega | esteira | 13/12/2026 |
| P-19 | Aviso de pasta `/Workspace/Shared` gravável por todos no deploy de QA e prod (aberta) | nada da entrega | esteira | 13/12/2026 |
| P-20 | Service principal com segredo OAuth para a esteira, no lugar do PAT (A validar na Free Edition) | nada da entrega | teste | 13/12/2026 |
| P-21 | GRANTs do Genie para o App de dev e 3 ajustes visuais do `app.py` (resolvida em 14/12/2026: GRANTs em `integracoes.md`, ajustes no `app.py`, MLH-01 e MLH-07) | ajustes do App de dev | Freitas | 13/12/2026 |

## 3. Pendências resolvidas, adiadas ou canceladas
| # | Pergunta | Dono | Situação |
|---|---|---|---|
| P-01 | Qual API? | Freitas | resolvida (D-10) |
| P-02 | Host do workspace Free Edition | Freitas | resolvida (fica fora do Git) |
| P-03 | O serverless alcança o BCB? | teste F0 | não (OB-07 a OB-10); tema trocado |
| P-04 | Repositório novo ou o do Sismos x Clima? | Freitas | resolvida (D-07) |
| P-05 | Pasta local do projeto | Freitas | resolvida (D-06) |
| P-06 | Chave do Focus anual | teste F1 | cancelada em 10/12/2026 (BCB saiu); achados em OB-14 e OB-15 |
| P-07 | Moeda da PTAX dentro do arquivo | Freitas | aprovada e feita no PC em 10/12/2026; cancelada com a saída do BCB |
| P-08 | Nomes das séries SGS 432, 433 e 1 | teste F1 | cancelada (BCB saiu) |
| P-09 | Nomes reais dos campos aninhados do EONET (`categories`, `sources`, `geometry`) | notebook 00e | resolvida em 10/12/2026 (00e): ver `docs/03-fontes/api-nasa-eonet.md` |
| P-10 | Nomes dos parâmetros do POWER (T2M, T2M_MAX, T2M_MIN, PRECTOTCORR, WS10M, RH2M), comunidade e valor de dado ausente | notebook 00e | resolvida em 10/12/2026 (00e): todos aceitos com community=AG; ausente = -999.0 |
| P-11 | Arquivo de fronteiras do Natural Earth: existe no caminho previsto, coluna com código ISO, licença | notebook 00e e página oficial | resolvida em 14/12/2026: arquivo e colunas confirmados no 00e; dados do Natural Earth são de domínio público, uso livre sem pedir permissão (naturalearthdata.com/about/terms-of-use, consultado em 14/12/2026) |
| P-12 | Funções `st_contains`, `st_point` e `st_geomfromgeojson` no serverless da Free Edition | notebook 00e | resolvida em 10/12/2026: `st_contains` de um quadrado com um ponto no meio devolveu `true` (OB-24) |
| P-13 | Ligação evento x país (ADR-012) | Freitas, depois do 00e | resolvida em 10/12/2026: ADR-012 aceita (D-13) |
| P-14 | App Radar de prod (2ª de 3 vagas de app da Free Edition) | Freitas | resolvida em 14/12/2026 (D-21): app `ft03-radar` criado pelo CD e ativo |
