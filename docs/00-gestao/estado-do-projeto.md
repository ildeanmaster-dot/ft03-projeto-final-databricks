# Estado do projeto

| Data | Fase | Situação |
|---|---|---|
| 09/12/2026 | F0 | Enunciado lido; plano e documentação criados; API do Banco Central aceita (D-03) |
| 09/12/2026 | F0 | Repositório criado e Git folder no workspace; DNS da Free Edition bloqueia .gov.br (OB-07 a OB-10) |
| 09/12/2026 | F1 | Extração do BCB no PC com landing pelo Git (D-08, D-09) |
| 09/12/2026 | F1 | Testes no Windows: 11 passando (OB-11 a OB-13). Primeira extração real do BCB com sucesso (OB-14, OB-15) |
| 10/12/2026 | F1 | Moeda da PTAX dentro do arquivo (P-07), 12 testes; nova extração com sucesso depois de uma falha passageira do SGS (OB-17) |
| 10/12/2026 | F0 | Rumo novo: API livre, ingestão dentro do Databricks (D-11). Testes 00c e 00d com cerca de 50 endpoints (OB-18, OB-19) |
| 10/12/2026 | F0 | Tema escolhido: Radar de eventos naturais (D-10). Documentação refeita; D-08 e D-09 revogadas |
| 10/12/2026 | F1 | 00e com 200 em todas as fontes (OB-20). `src/ft03` refeito para EONET, POWER e World Bank (18 testes); `00_setup` com controle novo; `01_ingestao_api` escrito |

## Próximo passo
Rodar `00_setup` e `01_ingestao_api` (fontes eonet, world_bank e referencia) e conferir a Landing. Depois: F2 Bronze.
