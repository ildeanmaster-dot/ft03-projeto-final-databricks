# Job

Desde 13/12/2026 o Job é definido no bundle, em `resources/job_radar.yml`, e publicado por ambiente (dev, QA e prod; ver [cicd.md](cicd.md)). O Job de prod (id 636380375770248) foi vinculado ao bundle com `databricks bundle deployment bind`. O notebook `notebooks/07_criar_job.py` é **legado**: não rodar, porque recriaria o Job fora do bundle.

- Nome: `ft03_radar_eventos_naturais` em prod, `[qa] ft03_radar_eventos_naturais` em QA e com prefixo `[dev <usuário>]` em dev
- Compute: serverless (nenhuma tarefa declara cluster)
- Agendamento: diário às 6h (America/Sao_Paulo), **pausado** nos três ambientes para não gastar cota
- Execuções simultâneas: 1 (duas execuções juntas disputariam a watermark)
- Tempo limite: 2 horas no Job, 1 hora por tarefa
- Aviso de falha: o `job_radar.yml` não define aviso por e-mail (no Job do 07 era o e-mail de quem rodou)
- Parâmetros: por tarefa (`base_parameters`); não há parâmetro no nível do Job, porque os dois não podem coexistir. `catalogo`, `data_inicio_eonet` e `max_pontos_power` vêm das variáveis do target

| Tarefa | Notebook | Depende de | Parâmetros além de `catalogo` |
|---|---|---|---|
| setup | 00_setup | - | - |
| ingestao_eonet | 01_ingestao_api | setup | fonte=eonet, modo_carga=incremental, data_inicio = `data_inicio_eonet` (vazio em prod: usa a watermark), data_fim vazio |
| bronze_eonet | 02_bronze | ingestao_eonet | fonte=eonet |
| silver_eonet | 03_silver_eonet | bronze_eonet | modo_carga=incremental |
| ingestao_world_bank | 01_ingestao_api | setup | fonte=world_bank, modo_carga=incremental |
| bronze_world_bank | 02_bronze | ingestao_world_bank | fonte=world_bank |
| silver_world_bank | 03_silver_world_bank | bronze_world_bank | - |
| ingestao_referencia | 01_ingestao_api | setup | fonte=referencia, modo_carga=incremental (carga única: se o arquivo já existe, não baixa de novo) |
| bronze_referencia | 02_bronze | ingestao_referencia | fonte=referencia |
| silver_referencia | 03_silver_referencia | bronze_referencia, silver_world_bank | - |
| silver_ordem_poligonos | 03_silver_ordem_poligonos | silver_eonet, silver_referencia | - |
| silver_evento_pais | 03_silver_evento_pais | silver_ordem_poligonos | modo_carga=incremental |
| silver_pontos_power | 03_silver_pontos_power | silver_ordem_poligonos | - |
| ingestao_power | 01_ingestao_api | silver_pontos_power | fonte=power, max_pontos_power (200 em prod, 20 em dev e QA) |
| bronze_power | 02_bronze | ingestao_power | fonte=power |
| silver_power | 03_silver_power | bronze_power | - |
| gold | 04_gold | silver_power, silver_world_bank, silver_evento_pais | - |
| funcoes_mcp | 09_funcoes_mcp | gold | - |
| manutencao_delta | 05_manutencao_delta | gold | retencao_horas=168 |
| validacao | 06_validacao | manutencao_delta, funcoes_mcp | - |

## Observações

- A referência de fronteiras (Natural Earth) é estática. Até 12/12 a ingestão `01c` e a Bronze dela rodavam à mão, fora do Job; desde 13/12 estão no Job (`ingestao_referencia`, `bronze_referencia`), para que um catálogo novo (dev, QA) monte a Silver sozinho. A ingestão não baixa de novo se o arquivo já existe.
- Três tarefas dependem só de `setup` (as ingestões de eonet, world_bank e referência) e podem rodar juntas; o limite da Free Edition é de 5 tarefas simultâneas.
- Retentativas: no serverless a auto-otimização pode repetir uma tarefa até 3 vezes; por isso uma tarefa que falhou pode aparecer mais de uma vez no histórico da execução.
- A tarefa `validacao` termina com `assert`: se uma regra crítica quebrar, o Job fica como falho.
