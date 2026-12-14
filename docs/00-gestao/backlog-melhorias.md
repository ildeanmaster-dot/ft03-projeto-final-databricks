# Backlog de melhorias (opcionais)

> Atualizado em 14/12/2026

Melhorias que não são exigidas pelo enunciado. Origem: revisão de boas práticas (BP-01 a BP-06), débito técnico (DT-03, DT-04, DT-05), pendências P-14 a P-21 e os ajustes do App. Regra de ouro: a entrega de 30/12/2026 já funciona; nada aqui pode quebrar o que está provado. Tudo é testado em dev, e QA e prod só mudam pela esteira.

Prioridade: **Alta** = melhora o que o avaliador vê ou protege a entrega; **Média** = qualidade de engenharia; **Baixa** = conforto ou depois da entrega.

## Onda 1: no PC e em dev, sem tocar em prod (pull request 2, mergeado em 14/12/2026)
| ID | Melhoria | Origem | Prioridade | Perfil | Como conferir | Status |
|---|---|---|---|---|---|---|
| MLH-01 | App: ano sem separador de milhar (2026, não 2,026), "Sem país (mar ou gelo)" no lugar de `None` e aviso amigável quando o Genie falha; troca do `use_container_width` (obsoleto no Streamlit) por `width="stretch"` | P-21 | Alta | ft03-dev-app | App de dev publicado e conferido aba por aba | Publicado em dev e prod (14/12/2026); conferência na tela com o Freitas |
| MLH-02 | `delta_util.py` com tipos, escape de apóstrofo no comentário da tabela e erro claro para MERGE sem chave; 5 testes novos sem Spark | BP-05 | Média | ft03-engenheiro-dados | `pytest` | Feito |
| MLH-03 | `ruff` no CI (configuração no `pyproject.toml`, escopo `src`, `tests` e `apps`); os 7 achados de 14/12 corrigidos | BP-03 | Média | ft03-engenheiro-esteira | `ruff check src tests apps` sem achados | Feito |
| MLH-04 | Testes da Silver rodando no CI: `requirements-dev.txt` com `pyspark` e Java 17 no job `testes` | BP-02, DT-03 | Média | ft03-engenheiro-esteira | CI do pull request com 0 testes pulados | Feito: CI do pull request 2 com 36 testes passados, nenhum pulado (14/12/2026) |
| MLH-05 | Actions atualizadas e fixas: `checkout@v7`, `setup-python@v7`, `setup-java@v6`, `databricks/setup-cli@v1.31.0` (a mesma CLI que publicou o CD de 14/12) | P-18, DT-04 | Média | ft03-engenheiro-esteira | CI e CD verdes sem aviso de Node 20 | Feito: CI e CD do pull request 2 verdes (14/12/2026) |
| MLH-06 | Widget `catalogo` validado em todos os notebooks (só minúsculas, números e `_`) antes de virar nome no SQL | BP-04 (parte 1) | Média | ft03-engenheiro-dados | Job de dev com 20 tarefas em `SUCCESS` | Feito: Job de dev 20 de 20 `SUCCESS` em 14/12/2026 (12 min 28 s) |
| MLH-07 | GRANTs que o App precisa para o Genie registrados em `integracoes.md` | P-21 | Baixa | ft03-documentador | doc | Feito |

## Onda 2: mexem em prod ou criam recurso (cada uma pede o OK do Freitas)
| ID | Melhoria | Origem | Prioridade | Risco e custo | Recomendação | Status |
|---|---|---|---|---|---|---|
| MLH-08 | App Radar de prod (`ft03-radar`, lê `ft03_final`) | P-14 | Média | ocupa a 2ª de 3 vagas de app; o app para sozinho 24 h depois de iniciado, então precisa ser iniciado no dia da apresentação | aprovado pelo Freitas em 14/12/2026: bloco de prod ativo na onda 1; o CD cria e inicia o app; depois, GRANTs do service principal em `ft03_final` | Feito: app `ft03-radar` criado pelo CD de 14/12/2026, ativo, GRANTs dados |
| MLH-09 | Despausar a agenda de prod (6h) | P-16 | Baixa | consome cota diária da Free Edition todo dia; uma falha de API vira e-mail de erro | manter pausada até a entrega; despausar só se quiser mostrar carga diária | Aguarda OK |
| MLH-10 | Genie por ambiente (painéis de dev e QA com Genie próprio) | P-15, DT-05 | Baixa | cria 2 Genie spaces e muda o painel nos 3 ambientes | manter aceito: só prod é apresentado | Aceito (rever se ele quiser) |

## Onda 3: depois da entrega (a partir de 31/12/2026)
| ID | Melhoria | Origem | Prioridade | Por que esperar |
|---|---|---|---|---|
| MLH-11 | Empacotar `src/ft03` como wheel no bundle e tirar a célula de `sys.path` dos notebooks | BP-01 | Média | muda como todos os notebooks importam o código; a apresentação explica a célula atual |
| MLH-12 | `IDENTIFIER()` e marcadores de parâmetro em todos os SQL montados com f-string (cerca de 70 comandos em 13 notebooks) | BP-04 (parte 2) | Baixa | diff grande; a validação do MLH-06 já fecha a porta de entrada |
| MLH-13 | Booleanos com prefixo `eh_` na Gold (`fato_evento.aberto`) | BP-06 | Baixa | quebra painel, Genie e funções do MCP que usam o nome atual |
| MLH-14 | `03_silver_eonet` usar `delta_util.criar_tabela` e `merge` em vez de SQL próprio | achado de 14/12 | Baixa | mesmo resultado; só reduz repetição |
| MLH-15 | Renovar o PAT do segredo `DATABRICKS_TOKEN` até cerca de 12/01/2027 ou trocar por service principal (A validar na Free Edition) | P-17, P-20, DT-06 | Alta depois de 01/2027 | não afeta a entrega |
| MLH-16 | Pasta `/Workspace/Shared` gravável por todos | P-19, DT-07 | Baixa | aceito: workspace de uma pessoa |

## Ciclo de cada item
1. Código no PC, na branch da onda; `pytest` e `ruff` locais.
2. `databricks bundle deploy -t dev -p ft03` e, quando mexe no Job, rodar o Job de dev.
3. Comandos git passados ao Freitas (commit, push); pull request para `main` (CI).
4. Merge pelo Freitas: o CD publica e roda QA; prod só com a aprovação dele no GitHub.
