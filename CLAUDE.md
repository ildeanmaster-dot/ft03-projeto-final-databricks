# CLAUDE.md: Projeto Final FT03 (Databricks)

Leia este arquivo inteiro antes de qualquer ação. Fonte de verdade do estado: `docs/00-gestao/estado-do-projeto.md` e `docs/00-gestao/decisoes-e-pendencias.md`. Contexto que não vai para o Git (host do workspace, passo atual): `_local/PROXIMO-CHAT.md`.

## O projeto
- Desafio final do Fast Track 03 de Engenharia de Dados (enunciado em PDF, fora do Git).
- Tema: **Radar de eventos naturais**, com NASA EONET v3 (eventos, categorias, fontes), NASA POWER (clima diário por ponto) e World Bank v2 (países e indicadores).
- A ingestão roda dentro do Databricks Free Edition (serverless).
- Medalhão no Unity Catalog: catálogo `ft03_final`, schemas landing, bronze, silver, gold e controle. Delta Lake e Job multi-tarefa.
- Nível alvo: Pleno. Entrega: 30/12/2026 até 12h (link do GitHub no Learning) e apresentação ao vivo no Databricks, explicando cada escolha.

## Decisões (detalhe em docs/00-gestao/decisoes-e-pendencias.md e docs/02-arquitetura/adr/)
- D-01 Nível Pleno. D-02 Projeto novo, sem mexer nos repositórios já entregues.
- D-04 Free Edition. D-05 GitHub `ildeanmaster-dot`; commit e push são feitos pelo Freitas. D-06 Pasta local `D:\Portifolio\FT03ProjetoFinalDatabricks`. D-07 Repositório `ft03-projeto-final-databricks`.
- D-03, D-08 e D-09 (Banco Central, extração no PC, landing pelo Git) foram substituídas ou revogadas em 10/12/2026: o DNS da Free Edition bloqueia todo .gov.br (OB-07 a OB-10).
- D-10 Radar de eventos naturais (ADR-010). D-11 Ingestão dentro do Databricks (ADR-011). D-12 Uma skill de documentação por API.
- ADR-012 (ligação evento x país por polígonos do Natural Earth e `st_contains`) aceita em 10/12/2026 (D-13). ADR-013 (ambientes por catálogo) aceita.

## Fluxo
Job (20 tarefas, `resources/job_radar.yml`): setup, ingestão e Bronze por fonte (`01_ingestao_api` com widget `fonte` = eonet, world_bank, referencia, power), 03_silver_*, 04_gold, 09_funcoes_mcp, 05_manutencao_delta, 06_validacao. A ingestão do POWER depende da Silver de eventos. Desenho em `docs/02-arquitetura/arquitetura.md` e `docs/05-operacao/job.md`.

## Como trabalhar com o Freitas (regras dele)
- Didático e um passo por vez. Cada passo com **Ação**, **Por quê**, **O que acontece** e **Conferência (só leia, não é para colar)**. Um comando por bloco.
- Nada inferido: fato sem doc oficial ou teste real fica marcado "A validar" (skill `dados-sem-inferencia`). País de evento só por regra documentada (ADR-012).
- Sem travessão nos textos. Português.
- Cada célula de notebook com `DBTITLE` e comentário em cada linha; arquivo começa com resumo (O que faz, Por quê, Resultado esperado).
- Notebooks `.py` sempre com o bloco `# /// script` (environment_version 6) e **sem quebra de linha no final**, senão o Pull da Git folder dá conflito (OB-08).
- Células SQL: comentário em linha própria, antes do comando; nunca `; -- comentário` no fim da célula (PARSE_EMPTY_STATEMENT, OB-21).
- `.gitattributes` só com `* text=auto eol=lf`: o Databricks avisa contra `eol=crlf`.
- No Databricks só Pull e executar; editar só no PC. Nunca Continue merge nem Reset; se aparecer `<<<<<<<`, apagar e recriar a Git folder.
- Repositório público: sem credencial, sem e-mail, sem caminho pessoal do workspace, sem notas de fala. Nunca abrir nem colar links autoLogin.
- Não contornar o bloqueio de rede da Free Edition (IP direto, DNS alternativo, proxy): é controle de segurança da plataforma.
- Respeitar as políticas de uso das APIs (Nominatim descartado por isso, ADR-012).
- Criar recurso no workspace, dar push ou publicar só com confirmação dele.

## CI/CD e ambientes (desde 13/12/2026, ADR-013, `docs/05-operacao/cicd.md`)
- Mesmo workspace, separação por catálogo: dev `ft03_dev`, QA `ft03_qa`, prod `ft03_final`. Bundle `ft03_radar` em `databricks.yml` e `resources/` (Job de 20 tarefas, painel, App só em dev).
- Ciclo: `databricks bundle deploy -t dev -p ft03` no PC, branch e pull request (CI: pytest e validate), merge em `main` pelo Freitas (CD publica e roda QA), aprovação de prod no GitHub.
- Deploy em QA e prod só pela esteira; do PC, só `-t dev`. Não publicar o painel pela Git folder nem editar o rascunho dele lá.
- Desde a onda 3 (14/12/2026, MLH-11) o deploy gera a wheel do `src/ft03` com `uv build --wheel` (`artifacts` em `databricks.yml`) e o Job a instala pelo ambiente `padrao`; à mão na Git folder, os notebooks importam do `src/`.
- `07_criar_job` é legado (Job e painel de prod estão vinculados ao bundle); `08`/`08a` só cuidam do Genie.
- O PAT do segredo `DATABRICKS_TOKEN` vale 30 dias (criado em 13/12/2026). Pendências em `decisoes-e-pendencias.md` (P-14 a P-21).

## Skills a carregar
- Das APIs: api-nasa-eonet, api-nasa-power, api-world-bank-indicadores (e api-open-meteo e api-usgs-terremotos, se precisar).
- Da plataforma: databricks-lab-free-edition, databricks-eng-dados, pyspark-boas-praticas-eng-dados, lakeflow-pipelines-bundles, dados-sem-inferencia, engenheiro-dados-senior.
- Dos projetos anteriores (padrões): desafio-python-ft03-context e sismos-clima-databricks-context.
- Nas fases: databricks-performance-tuning (F5), curso-aibi-dashboards-databricks (F7).

## Onde está cada coisa
- `src/ft03/`: `config.py` (endereços e parâmetros), `http_client.py` (retry, Retry-After, backoff, 200 sem JSON repete), `fontes.py` (cada endpoint, janelas, paginação do World Bank com conferência do total, grade do POWER), `landing.py` (grava o JSON intacto no volume).
- `tests/`: 5 arquivos; `pytest` dá 18 passados e 3 pulados (os da Silver pedem `pyspark`, DT-03).
- `src/ft03/` também tem `delta_util.py` (tabela com comentário e MERGE) e `silver_eonet.py`, `silver_power.py`, `silver_world_bank.py` (funções puras DataFrame para DataFrame).
- `notebooks/`: 00 a 00e (testes de rede e descoberta), `00_setup.sql` (catálogo, volume, controle.watermark, controle.execucoes, controle.arquivos, controle.validacoes), `01_ingestao_api.py` (widget `fonte`, usado pelo Job), `01a` a `01d` (fonte fixa + `%run`, para rodar à mão; OB-22), `02_bronze`, sete `03_silver_*`, `04_gold`, `05_manutencao_delta`, `06_validacao`, `09_funcoes_mcp`; legados `07`/`07a`; `08`/`08a` cuidam do Genie; `08b` é diagnóstico.
- `portal/`: portal de gestão (`python portal/gerar_portal.py` gera `portal/index.html` a partir de `docs/`). Requisitos com evidência em `docs/01-negocio/requisitos.md`, débito técnico em `docs/00-gestao/debito-tecnico.md`.
- A tarefa 4 do VS Code (extrair BCB) ficou obsoleta.
- `docs/`: 00-gestao, 01-negocio, 02-arquitetura (ADR-001 a 013), 03-fontes (uma página por API), 04-dados, 05-operacao, 06-apresentacao.

## Cronograma
F1 ingestão (até 13/12), F2 Bronze (14/12), F3 Silver com MERGE (15 a 17/12), F4 Gold (18 a 19/12), F5 Delta (20/12), F6 Job (21 a 22/12), F7 dashboard opcional (23/12), F8 docs (26 a 27/12), F9 ensaio (28 a 29/12), entrega 30/12 até 12h.

## Estado para a entrega (14/12/2026)
- Obrigatório atendido e conferido no workspace: matriz em `docs/01-negocio/requisitos.md`. P-11 a P-13 resolvidas; RQ-07 roda no `06_validacao`; o `00_setup.sql` roda no Job.
- Prints do Job de 20 tarefas trocados em 14/12 (execução de prod, 11 min 19 s).
- Falta para enviar: merge das docs (DT-02), ensaio (F9) e o link no Learning.
- Pendências opcionais abertas: P-15 a P-21.
