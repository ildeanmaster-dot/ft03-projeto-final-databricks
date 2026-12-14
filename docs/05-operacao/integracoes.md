# Integrações com agentes (MCP) e ferramentas

Conferido na documentação oficial em 12/12/2026 e testado no workspace Free Edition no mesmo dia.

## O que está ligado

| Servidor no `.mcp.json` | Endpoint | Para quê | Status |
|---|---|---|---|
| `ft03-genie-radar` | `/api/2.0/mcp/genie/<id do Genie Agent>` | Perguntas em linguagem natural sobre a Gold, pelo Genie Agent do painel | Testado 12/12 |
| `ft03-sql` | `/api/2.0/mcp/sql` | SQL direto no warehouse (tem `execute_sql_read_only`) | Testado 12/12 |
| `ft03-funcoes-system-ai` | `/api/2.0/mcp/functions/system/ai` | Funções de sistema do Unity Catalog | Conectado 12/12 |
| `ft03-funcoes-gold` | `/api/2.0/mcp/functions/ft03_final/gold` | Funções do Radar criadas pelo notebook 09: `fn_eventos_pais`, `fn_eventos_abertos`, `fn_clima_evento` | Testado 12/12 |

## Como funciona

- Os endpoints são os servidores MCP gerenciados do workspace (Public Preview). Exigem o preview **Managed MCP Servers** ligado em Previews.
- O `.mcp.json` não tem segredo: lê `FT03_DBX_HOST` e `FT03_DBX_MCP_TOKEN` das variáveis de ambiente do usuário no Windows.
- O token é pessoal (PAT), com validade curta. Cada chamada respeita as permissões do Unity Catalog do dono do token.
- Cada função do notebook 09 vira uma ferramenta; o comentário da função e dos parâmetros vira a descrição que o agente lê.

## Databricks App (vitrine do Radar)

- Código em `apps/radar/` (Streamlit): abas Resumo, Por país, Eventos abertos, Clima do evento e Pergunte ao Genie.
- Recurso do bundle em `resources/app_radar.yml`, só nos targets dev (`ft03-radar-dev`, lê `ft03_dev`) e prod (`ft03-radar`, lê `ft03_final`). A Free Edition aceita até 3 apps, e cada app para sozinho 24 h depois de iniciado.
- Recursos do app: SQL warehouse (CAN_USE) e Genie Agent (CAN_RUN). O app usa o próprio service principal, sem token no código.
- Depois do 1º deploy de cada target, dar leitura ao service principal do app (o client id sai de `databricks apps get <nome> -o json`):

```sql
GRANT USE CATALOG ON CATALOG <catalogo> TO `<client id do app>`;
GRANT USE SCHEMA, SELECT, EXECUTE ON SCHEMA <catalogo>.gold TO `<client id do app>`;
```

- A aba "Pergunte ao Genie" usa o Genie Agent de prod, que consulta `ft03_final.gold` com a identidade de quem pergunta (aqui, o service principal do app). Por isso o app de dev também precisa de leitura em prod (conferido com `SHOW GRANTS` em 14/12/2026):

```sql
GRANT USE CATALOG ON CATALOG ft03_final TO `<client id do app>`;
GRANT USE SCHEMA, SELECT ON SCHEMA ft03_final.gold TO `<client id do app>`;
```

- O CAN RUN no Genie Agent vem do recurso `genie-radar` do bundle, sem GRANT manual.
- Publicar e iniciar: `databricks bundle deploy -t dev --profile ft03` e, depois que terminar, `databricks bundle run app_radar -t dev --profile ft03`.
- 12/12/2026: app de dev publicado e rodando; aguarda a Gold de dev para mostrar dados.

## O que não dá na Free Edition

- `system.ai.dbsql` e `system.ai.sandbox` pelo Unity Gateway: exigem o preview de conta Enhanced Unity Gateway, e a Free Edition não tem console de conta.
- MCP próprio hospedado em Databricks Apps: não aceita token pessoal e o app OAuth é criado no console de conta.
- Service principal com OAuth M2M, SSO e SCIM: limitações da Free Edition.

## Fontes

- https://learn.microsoft.com/azure/databricks/getting-started/free-edition-limitations
- https://learn.microsoft.com/azure/databricks/agents/mcp-tools/managed-mcp
- https://learn.microsoft.com/azure/databricks/agents/mcp-tools/genie-agent
- https://learn.microsoft.com/azure/databricks/agents/mcp-tools/databricks-sql
