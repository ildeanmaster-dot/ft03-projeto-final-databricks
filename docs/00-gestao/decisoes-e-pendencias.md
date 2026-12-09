# Decisões e pendências

## Decisões
| ID | Data | Decisão | Origem |
|---|---|---|---|
| D-01 | 09/12/2026 | Nível alvo Pleno | coordenação do projeto |
| D-02 | 09/12/2026 | Projeto novo, sem alterar os repositórios já entregues (energia-clima e sismos-clima) | regra do Freitas |
| D-03 | 09/12/2026 | API do Banco Central: PTAX (Moedas, CotacaoMoedaPeriodo), Focus (ExpectativasMercadoAnuais) e SGS (ADR-001) | Freitas, cartão de decisão |
| D-04 | 09/12/2026 | Conta Databricks: Free Edition | Freitas |
| D-05 | 09/12/2026 | GitHub: conta ildeanmaster-dot (a mesma do projeto anterior); push sai do Windows do Freitas | Freitas |
| D-06 | 09/12/2026 | Pasta local: D:\Portifolio\FT03ProjetoFinalDatabricks | Freitas (unidade D) |
| D-08 | 09/12/2026 | Manter o BCB; a extração roda no PC (mesmo código `src/ft03`) e envia o JSON bruto ao volume com `databricks fs cp`. Bronze em diante no Databricks (ADR-008) | Freitas, cartão de decisão |
| D-07 | 09/12/2026 | Repositório público novo `ildeanmaster-dot/ft03-projeto-final-databricks` | Freitas, cartão de decisão |

## Pendências
| ID | Pergunta | Dono | Situação |
|---|---|---|---|
| P-01 | Qual API? (ADR-001) | Freitas | resolvida (D-03) |
| P-02 | Host do workspace Free Edition | Freitas | aberta |
| P-03 | O serverless alcança `olinda.bcb.gov.br` e `api.bcb.gov.br`? | teste F0 | 09/12/2026: **não**, ConnectionError nos 4 endpoints. DNS bloqueia BCB, BrasilAPI e IBGE; só Open-Meteo e pypi passam (D-08) |
| P-04 | Repositório novo ou o do Sismos x Clima? | Freitas | resolvida (D-07) |
| P-05 | Pasta local do projeto | Freitas | resolvida (D-06) |
| P-06 | Chave de negócio exata do Focus anual (`baseCalculo`, `IndicadorDetalhe`) | teste F1 | A validar |
