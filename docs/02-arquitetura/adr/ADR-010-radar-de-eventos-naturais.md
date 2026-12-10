# ADR-010: Escolha das APIs: Radar de eventos naturais

- Status: Aceita pelo Freitas em 10/12/2026 (cartão de decisão)
- Data: 10/12/2026
- Substitui: ADR-001 (Banco Central)

## Contexto
- Em 10/12/2026 o Freitas definiu que a API é livre e que a ingestão precisa rodar dentro do Databricks.
- A Free Edition só libera uma lista de domínios que não é publicada. Testamos cerca de 50 endpoints nos notebooks 00c e 00d (OB-18, OB-19).
- Responderam 200 no serverless: NASA EONET, NASA POWER, World Bank, Open-Meteo, USGS, Nominatim e raw.githubusercontent.
- Todos os .gov.br e .leg.br falharam no DNS.

## Opções avaliadas
| Opção | APIs | Prós | Contras |
|---|---|---|---|
| **A. Radar de eventos naturais (escolhida)** | NASA EONET + NASA POWER + World Bank | JSON aninhado de verdade (categorias, fontes e geometrias dentro do evento); eventos abertos mudam ao longo do tempo (MERGE real); a extração do clima depende dos eventos já tratados (endpoints relacionados de fato); domínio novo | EONET não informa o país do evento (ver ADR-012) |
| B. Clima e energia solar no Brasil | Open-Meteo + NASA POWER | tudo testado com 200; simples | arrays colunares pouco aninhados; próximo demais do projeto Sismos x Clima |
| C. Desenvolvimento por país | World Bank | simples | séries anuais: o incremental mostra pouco na apresentação |

## Decisão
Opção A. Entidades e endpoints em [plano-do-projeto.md](../../00-gestao/plano-do-projeto.md), seção 3.

## Consequências
- Não repete o Sismos x Clima (USGS + Open-Meteo), regra D-02.
- A própria NASA avisa que o EONET serve para visualização e referência geral, e não como fonte oficial de dado espacial ou temporal preciso. Isso será dito na apresentação.
- Limites de taxa das três APIs não são publicados: intervalo mínimo entre chamadas e retry com backoff (ADR-011).
