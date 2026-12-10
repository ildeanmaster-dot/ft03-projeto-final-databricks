# ADR-011: Ingestão dentro do Databricks (serverless)

- Status: Aceita em 10/12/2026
- Data: 10/12/2026
- Revoga: ADR-008 (extração no PC) e ADR-009 (landing pelo Git)

## Contexto
O Freitas definiu em 10/12/2026 que a ingestão precisa rodar no ambiente Databricks. As APIs da ADR-010 respondem 200 no serverless (notebook 00d).

## Decisão
- O notebook `01_ingestao_api` roda como tarefa do Job, com o widget `fonte` (eonet, power, world_bank).
- Ele chama a API com o cliente HTTP do projeto e grava o JSON exatamente como veio no volume `landing.raw`, em `fonte_entidade/ano=AAAA/mes=MM/dia=DD/`.
- O cliente HTTP (`src/ft03/http_client.py`) fica no repositório e é importado pelo notebook a partir da Git folder.
- Retry com backoff para 429, 5xx, timeout e erro de conexão; 4xx falha na hora.
- Intervalo mínimo entre chamadas e `User-Agent` que identifica o projeto sem dado pessoal.
- O PC deixa de extrair dados. `scripts/extrair.ps1`, `dados/landing/` e o notebook `01_landing_git_para_volume` saem do repositório.

## Consequências
- O Job fica completo: da API até a Gold, sem passo manual.
- Se um domínio sair da lista liberada, a tarefa de ingestão falha com erro de conexão e o runbook manda levar ao instrutor. Não há contorno do bloqueio de rede.
