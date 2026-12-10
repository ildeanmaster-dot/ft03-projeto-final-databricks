# Job

| Tarefa | Notebook | Depende de | Parâmetros |
|---|---|---|---|
| setup | 00_setup | - | catalogo |
| landing | 01_landing_git_para_volume | setup | catalogo |
| bronze | 02_bronze | landing | catalogo, lotes_novos (taskValue) |
| silver | 03_silver | bronze | catalogo |
| gold | 04_gold | silver | catalogo |
| manutencao_delta | 05_manutencao_delta | gold | catalogo |
| validacao | 06_validacao | manutencao_delta | catalogo |

Agendamento: diário (horário a definir), pausado até a entrega para não consumir cota.

Antes do Job: no PC, `.\scripts\extrair.ps1`, depois commit e push; no Databricks, Pull na Git folder (ADR-008, ADR-009).
