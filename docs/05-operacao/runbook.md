# Runbook

| Sintoma | Causa provável | Ação |
|---|---|---|
| Tarefa ingestao falhou com 429/5xx | API instável | rodar de novo (Repair run); a watermark não avançou |
| Tarefa ingestao falhou com 4xx | parâmetro inválido (data) | conferir parâmetros do Job |
| Silver falhou em RQ-02 | duplicata não tratada | ver lote em `bronze` por `_lote_id`; corrigir dedup |
| Dado errado publicado | bug na transformação | `RESTORE TABLE ... TO VERSION AS OF n` e reprocessar |
| Reprocessar um período | correção na fonte | Run now com `modo_carga=reprocessar` e a janela |
| Job copiou 0 arquivos | Pull não feito ou lote já copiado | conferir o último commit na Git folder e `SELECT * FROM controle.lotes` |
| Erro de sha256 na tarefa landing | arquivo alterado depois da extração | não editar arquivos em `dados/landing`; extrair de novo |
| Manifesto com `status: falha` | API falhou no PC | rodar `.\scripts\extrair.ps1` de novo; a watermark não avançou |
