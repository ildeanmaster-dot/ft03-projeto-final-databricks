# ADR-007: Orquestração por Lakeflow Job com notebooks

- Status: Aceita
- Data: 09/12/2026

## Contexto
O enunciado pede Workflow multi-tarefa com dependências e repasse de parâmetros.

## Decisão
Job com uma tarefa por notebook, parâmetros no nível do Job e `taskValues` entre tarefas. Lakeflow Declarative Pipelines não é usado.

## Consequências
Atende o enunciado literalmente e mantém o controle explícito do MERGE e da watermark, que seriam abstraídos num pipeline declarativo.
