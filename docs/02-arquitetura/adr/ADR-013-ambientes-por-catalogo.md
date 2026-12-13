# ADR-013: Ambientes dev, QA e prod por catálogo no mesmo workspace

- Status: **Aceita** em 12/12/2026 pelo Freitas
- Data: 12/12/2026

## Contexto
- A boa prática da Databricks é um workspace por ambiente, publicação por bundle (Declarative Automation Bundles, antes Databricks Asset Bundles) e CI/CD com service principal autenticado por workload identity federation (docs.databricks.com/dev-tools/ci-cd/best-practices, lida em 12/12/2026).
- A Free Edition tem 1 workspace e 1 metastore, sem account console nem APIs de conta (docs.databricks.com/aws/en/getting-started/free-edition-limitations, lida em 12/12/2026). Sem política de conta, não há workload identity federation.
- Os notebooks já recebem o catálogo pelo parâmetro `catalogo`.

## Decisão
| Ambiente | Target do bundle | Catálogo | Pasta de deploy | Quem publica |
|---|---|---|---|---|
| dev | `dev` (`mode: development`) | `ft03_dev` | pasta do usuário | o desenvolvedor, pela CLI |
| QA | `qa` (prefixo `[qa] `) | `ft03_qa` | `/Workspace/Shared/.bundle/ft03_radar/qa` | GitHub Actions |
| prod | `prod` (`mode: production`, branch `main`) | `ft03_final` | `/Workspace/Shared/.bundle/ft03_radar/prod` | GitHub Actions, com aprovação manual |

- O Job passa a ser definido em `resources/job_radar.yml`; o notebook `07_criar_job` vira legado.
- dev e QA rodam com recorte pequeno (`data_inicio_eonet` recente, `max_pontos_power` = 20) para poupar a cota diária.
- Autenticação do GitHub: segredo no repositório (token). Service principal com segredo OAuth gerado pelo admin do workspace: A validar na Free Edition.

## Consequências
- A separação é lógica (catálogo, pasta, nome do Job), não física: o mesmo metastore e a mesma cota servem aos três ambientes.
- `ft03_final` continua sendo o catálogo do painel, do Genie e da apresentação.
- O Job criado pelo notebook 07 precisa ser vinculado ao bundle (`databricks bundle deployment bind`) ou apagado antes do primeiro deploy em prod.
