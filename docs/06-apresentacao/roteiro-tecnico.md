# Roteiro técnico da demonstração

Ordem sugerida dentro do Databricks (sem slides):
1. Catalog Explorer: catálogo, schemas, volume com pastas por data, comentários.
2. Job: DAG, parâmetros, última execução Succeeded.
3. `src/ft03`: cliente HTTP (retry, paginação) e watermark.
4. Notebooks 01 a 04: o que cada um lê, grava e por que PySpark ou SQL.
5. Idempotência: rodar a Silver duas vezes, mesma contagem, nova versão no histórico.
6. Delta: `DESCRIBE HISTORY`, `VERSION AS OF`, OPTIMIZE e VACUUM.
7. Gold respondendo as perguntas de negócio (e o dashboard, se existir).
