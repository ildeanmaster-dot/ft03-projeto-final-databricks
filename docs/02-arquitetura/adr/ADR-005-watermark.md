# ADR-005: Carga incremental por watermark

- Status: Aceita
- Data: 09/12/2026

## Contexto
Evitar reprocessamento desnecessário na API.

## Decisão
Tabela `controle.watermark` com a última data carregada por entidade; a ingestão pede só da watermark em diante (com 1 dia de sobreposição) e atualiza a watermark só depois do sucesso. `modo_carga=reprocessar` ignora a watermark para a janela informada.

## Consequências
Sobreposição pequena + MERGE garantem que dado revisado pela fonte seja atualizado sem duplicar.
