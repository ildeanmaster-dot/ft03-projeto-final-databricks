# Estratégia incremental e resiliência

## Cliente HTTP (`src/ft03/http_client.py`)
- `requests.Session` com timeout (conexão, leitura).
- Retry com backoff exponencial e jitter para 429, 500, 502, 503, 504 e erros de conexão; respeita `Retry-After` quando vier.
- 4xx (exceto 429) falha na hora com mensagem clara: erro de parâmetro não se resolve tentando de novo.
- Intervalo mínimo entre chamadas (limite conservador, porque a fonte não publica limite).
- Cada chamada registra URL (sem segredos), status, tentativas, bytes e duração em `controle.execucoes`.

## Paginação
- Olinda: `$top=N&$skip=k*N` até a página vir vazia ou menor que N.
- PTAX e SGS: janelas de data (ex.: 1 mês por chamada) em vez de um período longo.

## Incremental
1. Ler `controle.watermark` da entidade.
2. Janela = (watermark - 1 dia) até `data_fim`.
3. Gravar landing, Bronze, MERGE na Silver.
4. Só então atualizar a watermark. Se algo falha no meio, a próxima execução pede a mesma janela de novo e o MERGE evita duplicata.

## Falhas
| Situação | Comportamento |
|---|---|
| 429 / 5xx temporário | retry com backoff; esgotou: tarefa falha e o Job mostra a falha |
| Resposta 200 vazia fora do esperado | registra aviso; regra de cobertura decide se falha |
| JSON inválido | falha a tarefa; arquivo não é gravado |
| Reexecução do mesmo dia | arquivo novo na landing (timestamp diferente), MERGE não duplica |
