# CI/CD e ambientes

Decisão: [ADR-013](../02-arquitetura/adr/ADR-013-ambientes-por-catalogo.md). Estado conferido em 13/12/2026.

## Ambientes (mesmo workspace Free Edition, separados por catálogo)
| Ambiente | Target | Catálogo | Pasta de deploy | Nome do Job | Quem publica |
|---|---|---|---|---|---|
| dev | `dev` (`mode: development`) | `ft03_dev` | pasta do usuário (`.bundle`) | `[dev <usuário>] ft03_radar_eventos_naturais` | o desenvolvedor, pela CLI no PC |
| QA | `qa` (prefixo `[qa] `) | `ft03_qa` | `/Workspace/Shared/.bundle/ft03_radar/qa` | `[qa] ft03_radar_eventos_naturais` | GitHub Actions (CD), a cada merge em `main` |
| prod | `prod` (`mode: production`, branch `main`, `run_as` pela variável `usuario_execucao`) | `ft03_final` | `/Workspace/Shared/.bundle/ft03_radar/prod` | `ft03_radar_eventos_naturais` | GitHub Actions (CD), depois da aprovação manual |

- dev e QA usam recorte pequeno (`data_inicio_eonet` = 2026-11-01, `max_pontos_power` = 20). Prod usa a watermark e `max_pontos_power` = 200.
- A agenda (6h, America/Sao_Paulo) é criada **pausada** nos três ambientes. Despausar a de prod é decisão pendente (cota diária).

## Arquivos
| Arquivo | O que tem |
|---|---|
| `databricks.yml` | bundle `ft03_radar`, variáveis (`catalogo`, `data_inicio_eonet`, `max_pontos_power`, `usuario_execucao`) e targets `dev`, `qa`, `prod` |
| `resources/job_radar.yml` | o Job com 20 tarefas (desenho em [job.md](job.md)) |
| `resources/painel_radar.yml` | o painel AI/BI: `dataset_catalog` pelo target, `embed_credentials: true`, `parent_path` fixo em prod para não recriar o painel (id e link novos) |
| `resources/app_radar.yml` | o Databricks App Radar em dev (`ft03-radar-dev`) e prod (`ft03-radar`, desde 14/12/2026, D-21); QA não tem app. O CD roda `bundle run app_radar -t prod` depois do deploy, porque o deploy não reinicia o app |
| `.github/workflows/ci.yml` | CI: em todo pull request para `main` (e à mão), roda `pytest` e `databricks bundle validate` para `qa` e `prod`. Não publica nada |
| `.github/workflows/cd.yml` | CD: em push em `main` (ignora `docs/**`, `**.md` e `evidencias/**`) e à mão. Publica e roda o Job de QA (o `06_validacao` é o portão); depois o Environment `prod` pede aprovação e publica em prod, **sem rodar o Job** |

## Ciclo de trabalho
1. Editar no PC e publicar em dev: `databricks bundle deploy -t dev -p ft03` (rodar o Job de dev se a mudança mexe no pipeline). Desde a onda 3 (MLH-11) o deploy gera a wheel do `src/ft03` com `uv build --wheel`: o `uv` precisa estar no PC; no CD ele vem do `astral-sh/setup-uv`.
2. Criar uma branch, commit e push, e abrir o pull request para `main`. O CI testa.
3. Merge em `main` (feito pelo Freitas). O CD publica em QA e roda o Job de QA.
4. Se o Job de QA passar, o GitHub pede a aprovação do Environment `prod`. Aprovado, publica em prod.

Regras:
- QA e prod só pela esteira (GitHub Actions). Do PC, só `-t dev`.
- Mudança só de documentação não dispara o CD.
- O painel é publicado pelo bundle: não publicar pela Git folder nem editar o rascunho dele lá (ver [dashboard-e-genie.md](dashboard-e-genie.md)).
- O Genie Agent continua com o notebook `08a` (fora do bundle).

## Comandos (terminal do VS Code, na raiz do repositório)
| Para quê | Comando |
|---|---|
| Conferir a CLI (mínimo 0.218.0; no PC, v1.17 instalada pelo winget) | `databricks -v` |
| Validar o bundle de dev | `databricks bundle validate -t dev -p ft03` |
| Publicar em dev | `databricks bundle deploy -t dev -p ft03` |
| Rodar o Job de dev | `databricks bundle run job_radar -t dev -p ft03` |
| Ver o que foi publicado | `databricks bundle summary -t dev -p ft03` |
| Ver as execuções do CI e do CD | `gh run list` |
| Ver os checks de um pull request | `gh pr checks <número>` |

`ft03` é o nome do perfil da CLI no PC; o endereço do workspace fica no perfil, fora do repositório.

## Segredos do GitHub (Settings > Secrets and variables > Actions)
| Nome | Conteúdo | Observação |
|---|---|---|
| `DATABRICKS_HOST` | endereço do workspace | |
| `DATABRICKS_TOKEN` | token pessoal (PAT) | criado em 13/12/2026 com validade de 30 dias: renovar antes de vencer, senão CI e CD falham na autenticação |
| `BUNDLE_VAR_usuario_execucao` | usuário que executa o Job em prod | |

Nenhum desses valores entra no repositório. O Environment `prod` (Settings > Environments > prod > Required reviewers) segura o deploy de prod até a aprovação manual; o 1º foi aprovado pelo Freitas.

## Vínculo com o que já existia em prod
O Job e o painel de `ft03_final` existiam antes do bundle (criados pelos notebooks 07 e 08a). Foram vinculados com `databricks bundle deployment bind`, para manter o mesmo id e o mesmo link:

| Recurso | Chave no bundle | Id em prod |
|---|---|---|
| Job | `job_radar` | 636380375770248 |
| Painel | `painel_radar` | 01f1f65a13e118ad8460435270bac887 |

Desde então o notebook `07_criar_job` é legado (não rodar: recriaria o Job fora do bundle) e o `08`/`08a` só cuidam do Genie.

## Execuções de prova (13/12/2026)
| Ambiente | Execução | Resultado |
|---|---|---|
| dev | run 334363704812708 | 20 de 20 tarefas, 11,3 min |
| QA | run 270060209336551 (deploy pela CLI, antes da esteira) | 20 de 20 tarefas, 10,5 min |
| 1º CD no GitHub | run 49125324561 | QA: Job QA run 722904039689387, 20 de 20 tarefas, 11 min. Prod: aprovado pelo Freitas; deploy sem mudanças |

Depois do 1º CD, prod conferido: Job com 20 tarefas, agenda pausada, painel com o mesmo link e ligado ao Genie.

## Problemas conhecidos
| Sintoma | Causa | Ação |
|---|---|---|
| `databricks bundle` não existe ou a versão é 0.18 | uma CLI antiga do pip está no PATH antes da do winget | `py -3.14 -m pip uninstall databricks-cli` e conferir com `databricks -v` |
| Silver da referência falha num catálogo novo | em `ft03_final` a referência tinha sido carregada à mão pelo `01c` | resolvido: `ingestao_referencia` e `bronze_referencia` entraram no Job |
| CI ou CD falha na autenticação | PAT vencido | gerar um PAT novo e trocar `DATABRICKS_TOKEN` |
| Painel de prod ganhou id ou link novo | `parent_path` do painel mudou | manter o `parent_path` de prod como está em `painel_radar.yml` |
| Aviso de pasta `Shared` gravável por todos no deploy de QA e prod | o root_path fica em `/Workspace/Shared` | registrado como pendência: revisar as permissões da pasta |
| Aviso de Node 20 nas actions | versão de `actions/checkout` | atualizar a action (pendência) |
| Painel de dev ou QA abre o Genie de prod | o `overrideId` do Genie é fixo no arquivo do painel | conhecido; Genie por ambiente é pendência |

## Limites da Free Edition
- Um só workspace e um só metastore: a separação é lógica (catálogo, pasta, nome do Job), e a cota é a mesma para os três ambientes.
- Sem workload identity federation (não há console de conta).
- Service principal com segredo OAuth para a esteira: A validar.
