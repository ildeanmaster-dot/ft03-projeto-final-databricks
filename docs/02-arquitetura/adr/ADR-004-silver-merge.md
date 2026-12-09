# ADR-004: Silver com MERGE por chave de negócio

- Status: Aceita
- Data: 09/12/2026

## Contexto
Reexecuções não podem duplicar dados (Pleno).

## Decisão
Deduplicar o lote com `row_number()` pela chave e maior `_ingestao_ts`, depois `MERGE` com `WHEN MATCHED AND hash diferente THEN UPDATE` e `WHEN NOT MATCHED THEN INSERT`.

## Consequências
Idempotência demonstrável: rodar duas vezes e mostrar a mesma contagem e uma nova versão no histórico.
