# CI/CD e ambientes

Decisão: [ADR-013](../02-arquitetura/adr/ADR-013-ambientes-por-catalogo.md).

## Arquivos
- `databricks.yml`: bundle, variáveis e targets `dev`, `qa`, `prod`.
- `resources/job_radar.yml`: o Job com 20 tarefas (inclui a carga da referência e o 09_funcoes_mcp).
- `.github/workflows/ci.yml`: em todo pull request para `main`, roda `pytest` e `databricks bundle validate` para `qa` e `prod`.

## Comandos (terminal do VS Code, na raiz do repositório)
| Para quê | Comando |
|---|---|
| Conferir a CLI (mínimo 0.218.0) | `databricks -v` |
| Validar o bundle de dev | `databricks bundle validate -t dev -p <perfil>` |
| Publicar em dev | `databricks bundle deploy -t dev -p <perfil>` |
| Rodar o Job de dev | `databricks bundle run job_radar -t dev -p <perfil>` |
| Ver o que foi publicado | `databricks bundle summary -t dev -p <perfil>` |

## Segredos do GitHub (Settings > Secrets and variables > Actions)
| Nome | Conteúdo |
|---|---|
| `DATABRICKS_HOST` | endereço do workspace |
| `DATABRICKS_TOKEN` | token de acesso (ou, se o service principal funcionar na Free Edition, trocar por `DATABRICKS_CLIENT_ID` e `DATABRICKS_CLIENT_SECRET`) |
| `BUNDLE_VAR_usuario_execucao` | usuário que executa o Job em prod |

Nenhum desses valores entra no repositório.
