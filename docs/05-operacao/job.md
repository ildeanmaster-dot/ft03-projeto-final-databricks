# Job

O Job é criado pelo notebook `notebooks/07_criar_job.py`, que calcula o caminho dos notebooks a partir da própria Git folder (o repositório não guarda caminho pessoal). Rodar de novo atualiza o Job com o mesmo nome em vez de criar outro.

- Nome: `ft03_radar_eventos_naturais`
- Compute: serverless (nenhuma tarefa declara cluster)
- Agendamento: diário às 6h (America/Sao_Paulo), criado **pausado** para não gastar cota
- Execuções simultâneas: 1 (duas execuções juntas disputariam a watermark)
- Tempo limite: 2 horas no Job, 1 hora por tarefa
- Aviso de falha: e-mail de quem rodou o 07 (definido na hora, fora do repositório)
- Parâmetros: por tarefa (`base_parameters`); não há parâmetro no nível do Job, porque os dois não podem coexistir

| Tarefa | Notebook | Depende de | Parâmetros além de `catalogo` |
|---|---|---|---|
| setup | 00_setup | - | - |
| ingestao_eonet | 01_ingestao_api | setup | fonte=eonet, modo_carga=incremental, data_inicio e data_fim vazios (usa a watermark) |
| bronze_eonet | 02_bronze | ingestao_eonet | fonte=eonet |
| silver_eonet | 03_silver_eonet | bronze_eonet | modo_carga=incremental |
| ingestao_world_bank | 01_ingestao_api | setup | fonte=world_bank, modo_carga=incremental |
| bronze_world_bank | 02_bronze | ingestao_world_bank | fonte=world_bank |
| silver_world_bank | 03_silver_world_bank | bronze_world_bank | - |
| silver_referencia | 03_silver_referencia | setup | - |
| silver_ordem_poligonos | 03_silver_ordem_poligonos | silver_eonet, silver_referencia | - |
| silver_evento_pais | 03_silver_evento_pais | silver_ordem_poligonos | modo_carga=incremental |
| silver_pontos_power | 03_silver_pontos_power | silver_ordem_poligonos | - |
| ingestao_power | 01_ingestao_api | silver_pontos_power | fonte=power, max_pontos_power=200 |
| bronze_power | 02_bronze | ingestao_power | fonte=power |
| silver_power | 03_silver_power | bronze_power | - |
| gold | 04_gold | silver_power, silver_world_bank, silver_evento_pais | - |
| manutencao_delta | 05_manutencao_delta | gold | retencao_horas=168 |
| validacao | 06_validacao | manutencao_delta | - |

## Observações

- A referência de fronteiras (Natural Earth) é estática: a ingestão `01c` e a Bronze dela rodaram uma vez à mão e ficam fora do Job diário; o Job só refaz a Silver a partir da Bronze.
- No máximo 3 tarefas rodam ao mesmo tempo (as três que dependem de `setup`), abaixo do limite de 5 tarefas simultâneas da Free Edition.
- Retentativas: no serverless a auto-otimização pode repetir uma tarefa até 3 vezes; por isso uma tarefa que falhou pode aparecer mais de uma vez no histórico da execução.
- A tarefa `validacao` termina com `assert`: se uma regra crítica quebrar, o Job fica como falho.
