# Documentação do projeto

Organizada por assunto. Cada pasta responde a uma pergunta.

| Pasta | Pergunta que responde | Documentos |
|---|---|---|
| [00-gestao](00-gestao/) | Como o projeto está sendo conduzido? | plano, cronograma, equipe, estado, decisões, débito técnico, riscos, checklist de entrega, lições |
| [01-negocio](01-negocio/) | Que problema resolve e o que é obrigatório? | visão geral, perguntas de negócio, requisitos (matriz de aceite), glossário |
| [02-arquitetura](02-arquitetura/) | Como foi desenhado e por quê? | arquitetura, modelo da Gold, ADR-001 a ADR-013 |
| [03-fontes](03-fontes/) | De onde vêm os dados? | uma página por API, fronteiras de países, estratégia incremental e resiliência |
| [04-dados](04-dados/) | O que existe em cada camada? | dicionário Landing, Bronze, Silver, Gold; regras de qualidade |
| [05-operacao](05-operacao/) | Como roda e como recuperar falhas? | Job, CI/CD e ambientes, parâmetros, runbook, painel e Genie, integrações MCP |
| [06-apresentacao](06-apresentacao/) | Como mostrar o projeto no Databricks? | roteiro técnico da demonstração |

## Convenções
- Datas no formato DD/MM/AAAA; horários em UTC quando vierem da fonte.
- Nada inferido: fato sem fonte oficial ou teste real fica marcado **A validar**.
- Identificadores: requisitos `RF-xx`/`RNF-xx`, decisões `D-xx`, pendências `P-xx`, riscos `R-xx`, regras de qualidade `RQ-xx`, lições `OB-xx`, ADR `ADR-xxx`.
- Nenhum documento contém credencial, e-mail pessoal, caminho pessoal do workspace ou nota de fala.
