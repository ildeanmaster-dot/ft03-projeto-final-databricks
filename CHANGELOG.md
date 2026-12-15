# Histórico de mudanças

Resumo por dia, tirado do histórico do Git. O detalhe de cada achado está em `docs/00-gestao/observacoes-e-licoes.md`.

## 14/12/2026 · Melhorias, onda 3 (branch `melhorias/onda-3`)
- `src/ft03` empacotado como wheel pelo bundle (`artifacts`, `uv build --wheel`, `dynamic_version`) e instalado pelo ambiente do Job (`environments`, versão 6); a célula de import usa a wheel e cai no `src/` quando o notebook roda à mão.
- `03_silver_eonet` usa `delta_util.criar_tabela` e `merge`.
- Valores vindos de dado ou de widget passam por marcador de parâmetro; comentários da Gold escapados.
- Onda 2 (agenda de prod e Genie por ambiente) fora do escopo, por decisão do Freitas; proposta de manter os booleanos da Gold (D-22).
- Job de dev com 20 de 20 tarefas `SUCCESS` com a wheel (13 min 20 s).
- Pull request 3 mergeado; CD com QA e prod `success`; Job de prod com a wheel 20 de 20 `SUCCESS` (14 min 40 s). D-22 aprovada.

## 14/12/2026 · Melhorias, onda 1 (branch `melhorias/onda-1`)
- Backlog de melhorias opcionais em três ondas (`docs/00-gestao/backlog-melhorias.md`) e perfis de execução em `equipe.md`.
- App Radar: ano sem separador de milhar, "Sem país (mar ou gelo)" no lugar de `None`, aviso amigável quando o Genie falha, `width="stretch"`.
- `delta_util.py` com tipos, escape de apóstrofo no comentário e erro claro para MERGE sem chave; 5 testes novos (23 passados, 3 pulados no PC).
- CI com `ruff` e testes da Silver com pyspark e Java 17; actions fixas (`checkout@v7`, `setup-python@v7`, `setup-java@v6`, `setup-cli@v1.31.0`).
- Widget `catalogo` validado em todos os notebooks antes de virar nome no SQL.
- Job de dev com 20 de 20 tarefas `SUCCESS` (12 min 28 s); validação com 12 regras `ok` e 1 aviso.

## 14/12/2026 · Auditoria de entrega
- Matriz de requisitos com evidência conferida no código e no workspace (`docs/01-negocio/requisitos.md`).
- Estado, cronograma, checklist de entrega, decisões e pendências atualizados; débito técnico criado (`docs/00-gestao/debito-tecnico.md`).
- Revisão de boas práticas e de nomenclatura (`docs/02-arquitetura/revisao-boas-praticas.md`).
- README com Job de 20 tarefas, caminho pelo bundle, seção de CI/CD e lista do que não rodar; notebooks 07, 07a e 08b marcados como legado ou apoio.
- Portal de gestão em `portal/` (gerado dos documentos).
- P-11 resolvida: dados do Natural Earth são de domínio público.
- Job de prod executado com 20 de 20 tarefas com sucesso (11 min 19 s); regras críticas de validação todas `ok`.

## 13/12/2026 · CI/CD
- Bundle `ft03_radar` com targets dev, QA e prod por catálogo; Job de 20 tarefas e painel no bundle; workflows de CI e CD (ADR-013).
- Painel com nomes de 2 níveis (catálogo vem do target); `08`/`08a` passam a cuidar só do Genie.
- Painel v4.1: formato de números e "Sem data" nos filtros.

## 12/12/2026 · Job, painel e integrações
- Job com 17 tarefas executado com sucesso; evidências do DAG e da execução.
- D-15: correção da ordem latitude e longitude dos polígonos de enchente (OB-35 a OB-37).
- `dim_pais` casa o World Bank por `WB_A3`, `ISO_A3_EH` e `ISO_A3` (OB-38).
- Painel AI/BI v2 a v4 e Genie Agent; integrações MCP (Genie, SQL e funções da Gold); Databricks App Radar.
- Roteiro técnico da apresentação.

## 10/12/2026 · Rumo novo e construção
- Tema trocado para o Radar de eventos naturais (ADR-010) com ingestão dentro do Databricks (ADR-011).
- Ingestão do EONET, World Bank, fronteiras e POWER; Bronze; Silver com MERGE; Gold em estrela; notebooks 05 e 06.
- Recorte do POWER (D-14) e POWER sem repetir pontos já pedidos (OB-31).

## 09/12/2026 · Fase 0
- Plano, documentação e teste de conectividade; DNS da Free Edition bloqueia o Banco Central (OB-07 a OB-10).