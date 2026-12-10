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
- ADR-012 (ligação evento x país por polígonos do Natural Earth e `st_contains`) está **proposta**, depende do notebook 00e.

## Fluxo
Job: 00_setup, 01_ingestao_api (widget `fonte` = eonet, power, world_bank), 02_bronze, 03_silver_*, 04_gold, 05_manutencao_delta, 06_validacao. A ingestão do POWER depende da Silver de eventos. Desenho em `docs/02-arquitetura/arquitetura.md` e `docs/05-operacao/job.md`.

## Como trabalhar com o Freitas (regras dele)
- Didático e um passo por vez. Cada passo com **Ação**, **Por quê**, **O que acontece** e **Conferência (só leia, não é para colar)**. Um comando por bloco.
- Nada inferido: fato sem doc oficial ou teste real fica marcado "A validar" (skill `dados-sem-inferencia`). País de evento só por regra documentada (ADR-012).
- Sem travessão nos textos. Português.
- Cada célula de notebook com `DBTITLE` e comentário em cada linha; arquivo começa com resumo (O que faz, Por quê, Resultado esperado).
- Notebooks `.py` sempre com o bloco `# /// script` (environment_version 6) e **sem quebra de linha no final**, senão o Pull da Git folder dá conflito (OB-08).
- `.gitattributes` só com `* text=auto eol=lf`: o Databricks avisa contra `eol=crlf`.
- No Databricks só Pull e executar; editar só no PC. Nunca Continue merge nem Reset; se aparecer `<<<<<<<`, apagar e recriar a Git folder.
- Repositório público: sem credencial, sem e-mail, sem caminho pessoal do workspace, sem notas de fala. Nunca abrir nem colar links autoLogin.
- Não contornar o bloqueio de rede da Free Edition (IP direto, DNS alternativo, proxy): é controle de segurança da plataforma.
- Respeitar as políticas de uso das APIs (Nominatim descartado por isso, ADR-012).
- Criar recurso no workspace, dar push ou publicar só com confirmação dele.

## Skills a carregar
- Das APIs: api-nasa-eonet, api-nasa-power, api-world-bank-indicadores (e api-open-meteo e api-usgs-terremotos, se precisar).
- Da plataforma: databricks-lab-free-edition, databricks-eng-dados, pyspark-boas-praticas-eng-dados, lakeflow-pipelines-bundles, dados-sem-inferencia, engenheiro-dados-senior.
- Dos projetos anteriores (padrões): desafio-python-ft03-context e sismos-clima-databricks-context.
- Nas fases: databricks-performance-tuning (F5), curso-aibi-dashboards-databricks (F7).

## Onde está cada coisa
- `src/ft03/http_client.py`: cliente HTTP reaproveitado (retry, Retry-After, backoff, intervalo mínimo).
- `src/ft03/config.py`, `extrair.py`, `controle.py`, `landing.py` e `tests/`: ainda escritos para o BCB; serão adaptados na F1.
- `scripts/extrair.ps1`, `dados/landing/` e `notebooks/01_landing_git_para_volume.py`: obsoletos (ADR-011), a remover com `git rm`.
- `notebooks/`: 00 a 00d (testes de rede), 00e (descoberta do formato real), 00_setup.sql.
- `docs/`: 00-gestao, 01-negocio, 02-arquitetura (ADR-001 a 012), 03-fontes (uma página por API), 04-dados, 05-operacao, 06-apresentacao.

## Cronograma
F1 ingestão (até 13/12), F2 Bronze (14/12), F3 Silver com MERGE (15 a 17/12), F4 Gold (18 a 19/12), F5 Delta (20/12), F6 Job (21 a 22/12), F7 dashboard opcional (23/12), F8 docs (26 a 27/12), F9 ensaio (28 a 29/12), entrega 30/12 até 12h.

## A validar (próximos testes)
P-09 a P-13 em `docs/00-gestao/decisoes-e-pendencias.md`: campos aninhados do EONET, parâmetros e valor ausente do POWER, arquivo de fronteiras e licença, funções ST no serverless, decisão da ADR-012. Também: `CREATE WIDGET` + `IDENTIFIER(:catalogo || ...)` no 00_setup.sql.
