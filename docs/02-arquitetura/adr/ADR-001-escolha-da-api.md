# ADR-001: Escolha da API

- Status: **Substituída pela [ADR-010](ADR-010-radar-de-eventos-naturais.md) em 10/12/2026**
- Data: 09/12/2026

## Contexto
O enunciado exige várias entidades relacionadas, JSON aninhado e recorte/paginação. O instrutor recomendou BCB, BrasilAPI/IBGE e Open-Meteo e citou um caso real com a API do BCB.

## Decisão
Usar a API do Banco Central: PTAX (Moedas + CotacaoMoedaPeriodo), Focus (ExpectativasMercadoAnuais) e SGS. Comparação completa no plano do projeto, seção 2.

## Consequências
Relação dimensão/fato real (moeda -> cotações), incremental por data com `$filter` e paginação OData, volume alto no Focus. JSON menos profundo que o IBGE: o aninhamento vem do envelope OData e da normalização entre endpoints.
