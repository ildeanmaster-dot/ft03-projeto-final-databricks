# Runbook

| Sintoma | Causa provável | Ação |
|---|---|---|
| Ingestão falhou com 429 ou 5xx | API instável | Repair run; a watermark não avançou |
| Ingestão falhou com 4xx | parâmetro inválido (data, nome de parâmetro do POWER) | conferir parâmetros do Job e a skill da API |
| Ingestão falhou com erro de conexão ou DNS | domínio saiu da lista liberada da Free Edition | não contornar; registrar e levar ao instrutor |
| Silver falhou em RQ-02 | duplicata não tratada | ver o lote em `bronze` por `_lote_id`; corrigir o dedup |
| Dado errado publicado | bug na transformação | `RESTORE TABLE ... TO VERSION AS OF n` e reprocessar |
| Reprocessar um período | correção na fonte | Run now com `modo_carga=reprocessar` e a janela |
| POWER pediu 0 pontos | nenhum evento novo ou aberto, ou todos já carregados | conferir `silver.eonet_eventos` e `silver.power_clima_diario` |
