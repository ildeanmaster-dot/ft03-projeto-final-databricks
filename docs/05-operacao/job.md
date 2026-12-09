# Job

| Tarefa | Notebook | Depende de | Parâmetros |
|---|---|---|---|
| setup | 00_setup | - | catalogo |
| bronze | 02_bronze | setup | catalogo |
| silver | 03_silver | bronze | catalogo |
| gold | 04_gold | silver | catalogo |
| manutencao_delta | 05_manutencao_delta | gold | catalogo |
| validacao | 06_validacao | manutencao_delta | catalogo |

Agendamento: diário (horário a definir), pausado até a entrega para não consumir cota.

A extração roda antes, no PC: `python -m ft03.extrair` e depois `databricks fs cp` (ADR-008).
