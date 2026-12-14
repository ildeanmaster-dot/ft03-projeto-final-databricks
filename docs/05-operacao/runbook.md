# Runbook

| Sintoma | Causa provável | Ação |
|---|---|---|
| Ingestão falhou com 429 ou 5xx | API instável | Repair run; a watermark não avançou |
| Ingestão falhou com 4xx | parâmetro inválido (data, nome de parâmetro do POWER) | conferir parâmetros do Job e a skill da API |
| Ingestão falhou com erro de conexão ou DNS | domínio saiu da lista liberada da Free Edition | não contornar; registrar e levar ao instrutor |
| Silver falhou em RQ-02 | duplicata não tratada | ver o lote em `bronze` por `_lote_id`; corrigir o dedup |
| Dado errado publicado | bug na transformação | `RESTORE TABLE ... TO VERSION AS OF n` e reprocessar |
| Reprocessar um período | correção na fonte | Run now com `modo_carga=reprocessar` e a janela |
| POWER pediu 0 pontos | nenhum evento novo ou aberto, ou todos já carregados | conferir `silver.eonet_eventos` e `silver.power_clima_diario` |
| Ícone vermelho "Insights" numa tarefa verde | recomendação de desempenho do query profile (ex.: `silver_referencia`, contagem de `pais_ne_id` distintos em 177 linhas) | informativo; não muda resultado |
| `databricks bundle` não existe ou a CLI mostra 0.18 | CLI antiga do pip no PATH antes da do winget | `py -3.14 -m pip uninstall databricks-cli`; conferir com `databricks -v` |
| CI ou CD do GitHub falha na autenticação | PAT de `DATABRICKS_TOKEN` vencido (30 dias, criado em 13/12/2026) | gerar PAT novo e trocar o segredo |
| CD parou em QA | o Job de QA falhou (o `06_validacao` é o portão) | abrir a execução do `[qa]` Job, corrigir em dev, novo pull request; prod não é publicado |
| Mudança em prod não apareceu | o deploy de prod espera aprovação no Environment `prod`, ou a mudança era só de `docs/`/`.md` (não dispara CD) | aprovar no GitHub (Actions > CD) ou rodar o CD à mão |
| Job demorou muito na tarefa `setup` | A validar (1ª execução: 22 min 53 s numa tarefa que só cria objetos com IF NOT EXISTS) | abrir a tarefa e ver em que célula o tempo ficou; comparar com a próxima execução |

## Tempos medidos

| Data | Execução | Total | Observação |
|---|---|---|---|
| 12/12/2026 | 1ª, manual (Run now), 6h32 às 7h05 (horário de Brasília) | 32 min 30 s, Succeeded | `setup` 22 min 53 s (células somam cerca de 11 s; o restante provavelmente foi espera antes de rodar, A validar na próxima execução); `manutencao_delta` 4 min 34 s; `gold` 1 min 51 s; demais tarefas entre 11 s e 51 s. Sem o `setup`, cerca de 10 minutos |
| 12/12/2026 | 2ª, manual, 8h13 às 8h27, Job com 17 tarefas (D-15) | 13 min 51 s, Succeeded | `setup` voltou ao normal; no Run events, o `setup` passou de waitingForCompute para succeeded no mesmo minuto, o que reforça que os 22 minutos da 1ª execução foram espera pelo compute serverless |
| 13/12/2026 | dev, bundle, run 334363704812708, Job com 20 tarefas | 11,3 min, 20 de 20 | recorte de dev (`max_pontos_power` = 20) |
| 13/12/2026 | QA, bundle, run 270060209336551 | 10,5 min, 20 de 20 | deploy pela CLI, antes da esteira |
| 13/12/2026 | QA, 1º CD no GitHub (run 49125324561), Job QA run 722904039689387 | 11 min, 20 de 20 | prod aprovado pelo Freitas em seguida; deploy sem mudanças, Job de prod não rodou |

## Publicação
O Job e o painel são publicados pelo bundle (ver `cicd.md`). Do PC, só o target `dev`; QA e prod só pela esteira do GitHub. O notebook `07_criar_job` é legado.
