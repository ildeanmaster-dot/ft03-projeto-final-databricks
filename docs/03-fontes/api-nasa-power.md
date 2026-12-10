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
- Parâmetros previstos: T2M, T2M_MAX, T2M_MIN, PRECTOTCORR, WS10M, RH2M. Nomes e comunidade: A validar no 00e (P-10).

## Testes
| Data | Notebook | Resultado |
|---|---|---|
| 10/12/2026 | 00d | 200 em 0,19 s; resposta `type: Feature` com `geometry` Point e `properties.parameter` |
