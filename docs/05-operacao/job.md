# Job

| Tarefa | Notebook | Depende de | Parâmetros |
|---|---|---|---|
| setup | 00_setup | - | catalogo |
| ingestao_eonet | 01_ingestao_api | setup | catalogo, fonte=eonet, data_inicio, data_fim, modo_carga |
| bronze_eonet | 02_bronze | ingestao_eonet | catalogo, fonte=eonet |
| silver_eonet | 03_silver_eonet | bronze_eonet | catalogo |
| ingestao_power | 01_ingestao_api | silver_eonet | catalogo, fonte=power, max_pontos_power |
| bronze_power | 02_bronze | ingestao_power | catalogo, fonte=power |
| silver_power | 03_silver_power | bronze_power | catalogo |
| ingestao_world_bank | 01_ingestao_api | setup | catalogo, fonte=world_bank, data_inicio, data_fim |
| bronze_silver_world_bank | 02_bronze e 03_silver_world_bank | ingestao_world_bank | catalogo |
| gold | 04_gold | silver_power, bronze_silver_world_bank | catalogo |
| manutencao_delta | 05_manutencao_delta | gold | catalogo |
| validacao | 06_validacao | manutencao_delta | catalogo |

- Nomes dos notebooks são a proposta atual e podem mudar na F1.
- Agendamento: diário (horário a definir), pausado até a entrega para não consumir cota.
- Tudo roda dentro do Databricks (ADR-011).
