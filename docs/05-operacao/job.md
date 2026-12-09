# Job

| Tarefa | Notebook | Depende de | Parâmetros |
|---|---|---|---|
| setup | 00_setup | - | catalogo |
| ingestao | 01_ingestao_api | setup | data_inicio, data_fim, modo_carga, catalogo |
| bronze | 02_bronze | ingestao | catalogo, lote_id (taskValue) |
| silver | 03_silver | bronze | catalogo |
| gold | 04_gold | silver | catalogo |
| manutencao_delta | 05_manutencao_delta | gold | catalogo |
| validacao | 06_validacao | manutencao_delta | catalogo |

Agendamento: diário (horário a definir), pausado até a entrega para não consumir cota.
