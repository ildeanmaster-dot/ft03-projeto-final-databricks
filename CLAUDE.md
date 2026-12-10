# CLAUDE.md: Projeto Final FT03 (Databricks)

Leia este arquivo inteiro antes de qualquer ação. Fonte de verdade do estado: `docs/00-gestao/estado-do-projeto.md` e `docs/00-gestao/decisoes-e-pendencias.md`. Contexto que não vai para o Git (host do workspace, passo atual): `_local/PROXIMO-CHAT.md`.

## O projeto
Desafio final do Fast Track 03 de Engenharia de Dados (enunciado em PDF, fora do Git). Pipeline end-to-end no Databricks Free Edition com a API do Banco Central: PTAX (Moedas, CotacaoMoedaPeriodo), Focus (ExpectativasMercadoAnuais) e SGS. Arquitetura medalhão no Unity Catalog (catálogo `ft03_final`, schemas landing, bronze, silver, gold, controle), Delta Lake, Job multi-tarefa. Nível alvo: Pleno. Entrega: 30/12/2026 até 12h (link do GitHub no Learning) e apresentação ao vivo no Databricks, explicando cada escolha.

## Decisões (detalhe em docs/00-gestao/decisoes-e-pendencias.md e docs/02-arquitetura/adr/)
- D-01 Nível Pleno. D-02 Projeto novo, sem mexer nos repositórios já entregues.
- D-03 API do Banco Central (ADR-001). D-04 Conta Databricks Free Edition.
- D-05 GitHub `ildeanmaster-dot`; commit e push são feitos pelo Freitas. D-06 Pasta local `D:\Portifolio\FT03ProjetoFinalDatabricks`. D-07 Repositório `ft03-projeto-final-databricks`.
- D-08 O DNS do serverless da Free Edition bloqueia todo .gov.br e a BrasilAPI (testes 00 e 00b, OB-07 a OB-10). A extração roda no PC (ADR-008).
- D-09 Os JSON extraídos sobem pelo Git em `dados/landing` com manifesto por lote; a tarefa `01_landing_git_para_volume` copia para o volume só lotes novos, conferindo sha256 (ADR-009). Sem `databricks fs cp`.

## Fluxo
PC: `.\scripts\extrair.ps1` (ou tarefa 4 do VS Code) grava `dados/landing/<entidade>/ano=/mes=/dia=/*.json` e `dados/landing/_manifestos/<lote>.json`, depois git add, commit, push. Databricks: Pull na Git folder, Job: 00_setup, 01_landing_git_para_volume, 02_bronze, 03_silver, 04_gold, 05_manutencao_delta, 06_validacao.

## Como trabalhar com o Freitas (regras dele)
- Didático e um passo por vez. Cada passo com **Ação**, **Por quê**, **O que acontece** e **Conferência (só leia, não é para colar)**. Um comando por bloco.
- Nada inferido: fato sem doc oficial ou teste real fica marcado "A validar" (skill `dados-sem-inferencia`).
- Sem travessão nos textos. Português.
- Cada célula de notebook com `DBTITLE` e comentário em cada linha; arquivo começa com resumo (O que faz, Por quê, Resultado esperado).
- Notebooks `.py` sempre com o bloco `# /// script` (environment_version 6) e **sem quebra de linha no final**, senão o Pull da Git folder dá conflito (OB-08).
- No Databricks só Pull e executar; editar só no PC. Nunca Continue merge nem Reset; se aparecer `<<<<<<<`, apagar e recriar a Git folder.
- Repositório público: sem credencial, sem e-mail, sem caminho pessoal do workspace, sem notas de fala. Nunca abrir nem colar links autoLogin.
- Não contornar o bloqueio de rede da Free Edition (IP direto, DNS alternativo, proxy): é controle de segurança da plataforma.
- Criar recurso no workspace, dar push ou publicar só com confirmação dele.

## Skills a carregar
Primeiro ft03-projeto-final-databricks-context (contexto e estado deste projeto) e bcb-apis-dados-abertos (fatos testados da API). Depois databricks-lab-free-edition, databricks-eng-dados, pyspark-boas-praticas-eng-dados, lakeflow-pipelines-bundles, dados-sem-inferencia, engenheiro-dados-senior, desafio-python-ft03-context e sismos-clima-databricks-context (projetos anteriores, padrões). Nas fases: databricks-performance-tuning (F5), curso-aibi-dashboards-databricks (F7).

## Onde está cada coisa
- `src/ft03/`: config, http_client (retry, Retry-After, backoff), landing, controle (manifesto, watermark), extrair (4 entidades).
- `tests/`: 11 testes (pytest). `scripts/extrair.ps1`. `.vscode/` com tarefas 1 a 5.
- `notebooks/`: 00_teste_conectividade, 00b_diagnostico_rede, 00_setup.sql, 01_landing_git_para_volume (02 a 06 a escrever).
- `docs/`: 00-gestao (plano, cronograma, equipe, estado, decisões, riscos, lições), 01-negocio, 02-arquitetura (ADR-001 a 009), 03-fontes, 04-dados, 05-operacao, 06-apresentacao.

## Cronograma
F1 extração (até 13/12), F2 Bronze (14/12), F3 Silver com MERGE (15 a 17/12), F4 Gold (18 a 19/12), F5 Delta (20/12), F6 Job (21 a 22/12), F7 dashboard opcional (23/12), F8 docs (26 a 27/12), F9 ensaio (28 a 29/12), entrega 30/12 até 12h.

## A validar (próximos testes)
Campos reais do Focus anual e chave de negócio (P-06), códigos SGS 432/433/1, formato de data de cada endpoint, volume real da primeira extração, `CREATE WIDGET` + `IDENTIFIER(:catalogo || ...)` no 00_setup.sql, leitura de `/Workspace/...` pela tarefa 01.
