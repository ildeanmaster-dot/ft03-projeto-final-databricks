# ADR-003: Bronze em append com metadados

- Status: Aceita
- Data: 09/12/2026

## Contexto
A Bronze deve ser fiel e auditável.

## Decisão
Leitura com PySpark dos arquivos novos (lista controlada pelo lote) e append com `_ingestao_ts`, `_arquivo_origem` (`_metadata.file_path`), `_lote_id`, `_data_extracao`.

## Consequências
Nenhuma regra de negócio na Bronze; duplicatas são resolvidas na Silver.
