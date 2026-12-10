# Estratégia incremental e resiliência

## Cliente HTTP (`src/ft03/http_client.py`)
- `requests.Session` com timeout de conexão e de leitura (leitura alta, porque o indicador do World Bank já passou de 30 s).
- Retry com backoff exponencial e jitter para 429, 500, 502, 503, 504, timeout e erro de conexão; respeita `Retry-After` quando vier.
- 4xx (exceto 429) falha na hora: erro de parâmetro não se resolve tentando de novo.
- Intervalo mínimo entre chamadas, porque nenhuma das três fontes publica limite.
- `User-Agent` que identifica o projeto, sem dado pessoal.
- Cada chamada registra URL, status, tentativas, bytes e duração em `controle.execucoes`.

## Recorte e paginação por fonte
| Fonte | Como recorta |
|---|---|
| EONET eventos | janela de datas (`start`/`end`), 1 mês por chamada; mais uma chamada `status=open` |
| EONET categorias e fontes | chamada única |
| POWER | um ponto por chamada; período do evento mais 30 dias antes |
| World Bank | `page` de 1 até `pages`, com `per_page` alto; recorte por `date` |

## Incremental
1. Ler `controle.watermark` da entidade.
2. Janela = (watermark menos sobreposição) até `data_fim`. Sobreposição prevista: 7 dias no EONET, porque eventos recentes ganham geometrias e fecham depois (valor A validar com os dados).
3. Gravar Landing, Bronze e MERGE na Silver.
4. Só então atualizar a watermark. Se algo falha no meio, a próxima execução pede a mesma janela e o MERGE evita duplicata.
5. POWER: a lista de pontos e dias vem da Silver de eventos menos o que já existe em `silver.power_clima_diario`. O que já foi pedido não é pedido de novo.

## Falhas
| Situação | Comportamento |
|---|---|
| 429 ou 5xx temporário | retry com backoff; esgotou: tarefa falha e o Job mostra a falha |
| Erro de conexão em todas as tentativas | domínio pode ter saído da lista da Free Edition: tarefa falha, runbook manda levar ao instrutor |
| Resposta 200 vazia | registra aviso; janela sem evento é válida |
| JSON inválido | tarefa falha; arquivo não é gravado |
| Reexecução do mesmo dia | arquivo novo na Landing (timestamp diferente); MERGE não duplica |
