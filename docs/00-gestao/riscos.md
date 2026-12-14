# Riscos

| ID | Risco | Impacto | Mitigação |
|---|---|---|---|
| R-01 | Serverless bloquear o domínio da API (ocorreu com o BCB em 09/12) | alto | APIs escolhidas só entre as testadas com 200 (00c e 00d); runbook manda levar ao instrutor |
| R-02 | API sem limite de taxa publicado devolver 429 ou 503 | médio | retry com backoff e `Retry-After`; intervalo mínimo; `max_pontos_power` |
| R-03 | Campo aninhado do EONET com nome diferente do esperado | médio | notebook 00e antes do código; schema explícito na Silver |
| R-04 | Cota da Free Edition derrubar o compute no dia | médio | períodos curtos no desenvolvimento; carga histórica uma vez só |
| R-05 | Não saber explicar código na apresentação | alto | cada célula com título e comentário; banca simulada na F9 |
| R-06 | Credencial ou e-mail no Git | alto | revisão de segurança antes de cada push; `.gitignore` |
| R-07 | Prazo curto com fim de ano | médio | fluxo mínimo ponta a ponta até 19/12, depois endurecer |
| R-08 | Funções ST indisponíveis ou arquivo de fronteiras inválido | médio | não ocorreu: `st_contains` funcionou no serverless (OB-24) e o arquivo foi validado (P-11); ADR-012 aceita |
