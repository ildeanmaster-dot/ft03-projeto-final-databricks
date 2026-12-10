# Fonte: NASA POWER (Daily API)

Fontes oficiais (lidas em 10/12/2026):
- https://power.larc.nasa.gov/docs/services/api/temporal/daily/
- https://power.larc.nasa.gov/llms.txt

Sem autenticação.

## Endpoint usado
`/api/temporal/daily/point?parameters=...&community=...&latitude=...&longitude=...&start=AAAAMMDD&end=AAAAMMDD&format=JSON`

## Regras da fonte
- No máximo 20 parâmetros por pedido.
- Meteorologia: MERRA-2 desde 1981, depois GEOS FP-IT até alguns dias do tempo real. Dias recentes podem ser revisados.
- Pedir o mesmo local repetidamente pode bloquear a aplicação. Por isso o projeto guarda o que já foi pedido e limita os pontos por execução (`max_pontos_power`).

## Como o projeto usa
- Um pedido por ponto: coordenada do evento arredondada (regra nossa, passo A validar contra a resolução da fonte).
- Período: 30 dias antes do início do evento até o fim (ou hoje, se aberto), para a PN-03.
- Parâmetros: T2M, T2M_MAX, T2M_MIN, PRECTOTCORR, WS10M, RH2M, com `community=AG`: todos aceitos no 00e (P-10 resolvida).
- Resposta (00e): raiz `geometry, header, messages, parameters, properties, times, type`; `properties.parameter` com um objeto por parâmetro e chave de data AAAAMMDD.
- `header.fill_value` = -999.0 (dado ausente, vira nulo na Silver, RQ-05); `header.time_standard` = LST por padrão; fontes `GEOSIT` e `POWER`; versão da API v2.10.5.

## Testes
| Data | Notebook | Resultado |
|---|---|---|
| 10/12/2026 | 00d | 200 em 0,19 s; resposta `type: Feature` com `geometry` Point e `properties.parameter` |
| 10/12/2026 | 00e | 6 parâmetros, 7 dias: 200 em 0,61 s, 1.562 bytes, `messages` vazio |
