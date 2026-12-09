# Riscos

| ID | Risco | Impacto | Mitigação |
|---|---|---|---|
| R-01 | Serverless bloquear o domínio da API (**ocorreu em 09/12**, ADR-008) | alto | teste na F0; avisar o instrutor; plano B: extrair localmente e enviar ao volume com `databricks fs cp` |
| R-02 | API sem limite de taxa publicado devolver 429/503 | médio | retry com backoff exponencial e respeito a `Retry-After`; intervalo mínimo entre chamadas |
| R-03 | OData devolver página truncada sem aviso | médio | paginação por `$top/$skip` até página vazia; conferir contagem esperada |
| R-04 | Cota da Free Edition derrubar o compute no dia | médio | rodar períodos curtos no desenvolvimento; carga histórica uma vez só |
| R-05 | Não saber explicar código na apresentação | alto | cada célula com título e comentário; banca simulada na F9 |
| R-06 | Credencial ou e-mail no Git | alto | revisão de segurança antes de cada push; `.gitignore` para arquivos locais |
| R-07 | Prazo curto com fim de ano | médio | fluxo mínimo ponta a ponta até 19/12, depois endurecer |
