# Estado do projeto

| Data | Fase | Situação |
|---|---|---|
| 09/12/2026 | F0 | Enunciado lido; plano e documentação criados; API do Banco Central aceita (D-03) |
| 09/12/2026 | F0 | Repositório criado e Git folder no workspace; testes de rede: DNS da Free Edition bloqueia .gov.br (OB-07 a OB-10) |
| 09/12/2026 | F1 | Extração no PC com landing pelo Git (D-08, D-09); código `src/ft03` e 8 testes escritos; VS Code configurado |

| 09/12/2026 | F1 | Testes no Windows: 11 passando (OB-11 a OB-13). Primeira extração real, 01/01/2025 a 08/12/2026: lote `20261209T231539Z` com sucesso, 252 chamadas, 7,4 MB (OB-14, OB-15). Pendente a decisão P-07 (moeda da PTAX dentro do arquivo) |

## Próximo passo
Decidir P-07 e, se aprovado, ajustar `extrair.py` e os testes e refazer a extração. Depois: conferir de novo o lote, commit e push (feitos pelo Freitas), Pull na Git folder do Databricks e rodar `00_setup` e `01_landing_git_para_volume`.
