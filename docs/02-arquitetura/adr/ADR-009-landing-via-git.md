# ADR-009: Transporte da landing pelo Git

- Status: **Revogada pela [ADR-011](ADR-011-ingestao-no-serverless.md) em 10/12/2026**
- Data: 09/12/2026
- Complementa: ADR-008

## Contexto
A extração do BCB roda no PC (ADR-008). Era preciso levar os JSON ao volume `landing.raw`. O Freitas preferiu o Git ao `databricks fs cp`: tudo passa pelo repositório e pela Git folder, sem CLI configurada no PC.

## Decisão
1. `python -m ft03.extrair` grava em `dados/landing/<entidade>/ano=AAAA/mes=MM/dia=DD/` e o manifesto do lote em `dados/landing/_manifestos/<lote_id>.json` (arquivos, linhas, sha256, janelas, chamadas HTTP, status).
2. `git add`, `commit` e `push` levam o lote ao GitHub; Pull na Git folder traz para o workspace.
3. A primeira tarefa do Job (`01_landing_git_para_volume`) copia para o volume só os lotes com `status = sucesso` ainda ausentes de `controle.lotes`, confere o sha256 de cada arquivo e registra o lote.
4. A watermark é calculada dos manifestos versionados, então a extração local não precisa consultar o Databricks.

## Limites conferidos
| Limite | Valor | Fonte |
|---|---|---|
| Branch de trabalho na Git folder | 1 GB | docs.databricks.com/aws/en/repos/limits (atualizada em 02/12/2026) |
| Visualização de arquivo na interface | até 10 MB | mesma página |
| Ativos recomendados no workspace | até 20.000 arquivos | mesma página |
| Arquivo no GitHub | aviso acima de 50 MB, bloqueio acima de 100 MB | docs.github.com (A validar na data) |

Mitigação: páginas OData de 1.000 linhas e janelas de 31 dias deixam cada arquivo pequeno; Focus filtrado em 3 indicadores; histórico começa em 1º/jan do ano anterior. Volume real: A validar na primeira extração.

## Consequências
- Rastreabilidade dupla: o histórico do Git guarda o JSON bruto de cada lote e o volume guarda a mesma cópia conferida por hash.
- O Job não depende de rede externa; o Pull na Git folder é um passo manual antes do Run now (documentado no runbook).
- Dado bruto em repositório público: a API do BCB é pública e sem credencial, então não há dado sensível.
