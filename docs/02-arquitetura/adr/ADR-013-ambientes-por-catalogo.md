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

## Consequências observadas (13/12/2026)
- O Job (636380375770248) e o painel (01f1f65a13e118ad8460435270bac887) de prod foram vinculados ao bundle com `bundle deployment bind`: mesmo id, mesmo link. O `07_criar_job` virou legado e o `08`/`08a` só cuidam do Genie.
- O Job foi para 20 tarefas: `ingestao_referencia` e `bronze_referencia` entraram porque, num catálogo novo, a Silver da referência falhava (em `ft03_final` a referência tinha sido carregada à mão pelo `01c`); `funcoes_mcp` (notebook 09) também entrou.
- O painel usa nomes de 2 níveis (`gold.tabela`) e recebe o catálogo pelo `dataset_catalog` do target; em prod o `parent_path` fica fixo para o bundle não recriar o painel.
- Execuções de prova: dev 20 de 20 em 11,3 min; QA 20 de 20 em 10,5 min; 1º CD no GitHub com QA 20 de 20 em 11 min e prod aprovado pelo Freitas, deploy sem mudanças. Detalhe em `docs/05-operacao/cicd.md`.
- A esteira usa token pessoal (PAT de 30 dias, criado em 13/12/2026) nos segredos do GitHub; precisa ser renovado. Service principal com segredo OAuth continua A validar.
- O Genie Agent é um só (o de prod): os painéis de dev e QA abrem o Genie de prod. Genie por ambiente ficou como pendência.
- O App Radar existe só em dev; o de prod foi adiado pelo Freitas em 13/12/2026 (a Free Edition aceita 3 apps).
- O deploy em QA e prod avisa que a pasta em `/Workspace/Shared` é gravável por todos; ficou como pendência.
