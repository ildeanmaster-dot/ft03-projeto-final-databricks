# Decisões e pendências

## Decisões
| ID | Data | Decisão | Origem |
|---|---|---|---|
| D-01 | 09/12/2026 | Nível alvo Pleno | coordenação do projeto |
| D-02 | 09/12/2026 | Projeto novo, sem alterar os repositórios já entregues (energia-clima e sismos-clima) | regra do Freitas |
| D-03 | 09/12/2026 | API do Banco Central (ADR-001). **Substituída pela D-10 em 10/12/2026** | Freitas, cartão de decisão |
| D-04 | 09/12/2026 | Conta Databricks: Free Edition | Freitas |
| D-05 | 09/12/2026 | GitHub: conta ildeanmaster-dot; push sai do Windows do Freitas | Freitas |
| D-06 | 09/12/2026 | Pasta local: D:\Portifolio\FT03ProjetoFinalDatabricks | Freitas |
| D-07 | 09/12/2026 | Repositório público novo `ildeanmaster-dot/ft03-projeto-final-databricks` | Freitas, cartão de decisão |
| D-08 | 09/12/2026 | Extração do BCB no PC (ADR-008). **Revogada pela D-11 em 10/12/2026** | Freitas, cartão de decisão |
| D-09 | 09/12/2026 | Landing pelo Git (ADR-009). **Revogada pela D-11 em 10/12/2026** | Freitas |
| D-10 | 10/12/2026 | Tema Radar de eventos naturais: NASA EONET + NASA POWER + World Bank (ADR-010) | Freitas, cartão de decisão |
| D-11 | 10/12/2026 | A API é livre e a ingestão roda dentro do Databricks (ADR-011) | Freitas |
| D-12 | 10/12/2026 | Uma skill de documentação por API (World Bank, Open-Meteo, USGS, NASA EONET, NASA POWER) para validar e testar | Freitas |
| D-13 | 10/12/2026 | ADR-012 aceita: país do evento pelo polígono do Natural Earth com `st_contains`; ponto fora de qualquer polígono fica Sem país | Freitas |
| D-14 | 10/12/2026 | Recorte do POWER para a PN-03: 1ª observação de cada evento de tempestades, gelo, enchentes e vulcões, mais amostra fixa de incêndios por hash do evento (fração 0,017, cerca de 300 eventos; ajustada de 0,05 na OB-29). Cerca de 1.380 pontos em vez de 11.397 | Freitas |
| D-15 | 12/12/2026 | Polígonos de enchente com latitude e longitude trocadas: testar as duas ordens com `st_intersects` contra os países citados no título (`Flood in <país> <id>`, nomes do Natural Earth) e ficar com a que casa; a ordem da fonte vence se as duas casarem; sem confirmação, a geometria vai para as rejeitadas (notebook `03_silver_ordem_poligonos`, OB-36) | Freitas, cartão de decisão |

## Pendências
| ID | Pergunta | Dono | Situação |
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
| P-11 | Arquivo de fronteiras do Natural Earth: existe no caminho previsto, coluna com código ISO, licença | notebook 00e e página oficial | arquivo e colunas confirmados no 00e (177 países, `ISO_A3`, `WB_A3`); licença ainda A validar |
| P-12 | Funções `st_contains`, `st_point` e `st_geomfromgeojson` no serverless da Free Edition | notebook 00e | resolvida em 10/12/2026: `st_contains` de um quadrado com um ponto no meio devolveu `true` (OB-24) |
| P-13 | Ligação evento x país (ADR-012) | Freitas, depois do 00e | resolvida em 10/12/2026: ADR-012 aceita (D-13) |
