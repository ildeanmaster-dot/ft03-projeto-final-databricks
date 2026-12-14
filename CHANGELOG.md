# Histórico de mudanças

Resumo por dia, tirado do histórico do Git. O detalhe de cada achado está em `docs/00-gestao/observacoes-e-licoes.md`.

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