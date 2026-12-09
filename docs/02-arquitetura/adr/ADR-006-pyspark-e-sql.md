# ADR-006: Divisão entre PySpark e SQL

- Status: Aceita
- Data: 09/12/2026

## Contexto
O instrutor pediu variedade e justificativa.

## Decisão
Python para HTTP e controle; PySpark para Bronze e Silver (explode, window, DeltaTable.merge); Spark SQL para a Gold e manutenção Delta.

## Consequências
Cada linguagem onde é mais clara; as duas rodam no mesmo motor (sem diferença de desempenho para a mesma lógica).
