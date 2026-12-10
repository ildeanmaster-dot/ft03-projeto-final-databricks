# Regras de qualidade

| ID | Camada | Regra | Ação se falhar |
|---|---|---|---|
| RQ-01 | Silver | chave de negócio sem nulo (evento `id`, categoria `id`, país `iso3`) | descarta a linha e conta |
| RQ-02 | Silver | chave de negócio única após MERGE | falha a tarefa |
| RQ-03 | Silver | latitude entre -90 e 90 e longitude entre -180 e 180 | descarta e conta |
| RQ-04 | Silver | data de fechamento maior ou igual à primeira data da geometria | marca o evento e conta |
| RQ-05 | Silver | valor de dado ausente do POWER vira nulo (valor exato A validar no 00e) | converte e conta |
| RQ-06 | Gold | toda ponte aponta para categoria existente em `dim_categoria` | falha a tarefa |
| RQ-07 | Silver | agregados regionais do World Bank não entram em `dim_pais` | filtra e conta |
| RQ-08 | Ingestão | soma dos registros do World Bank igual ao `total` do cabeçalho | falha a tarefa |

Cada regra terá um teste negativo (dado propositalmente ruim) antes da entrega.

Implementação: notebook `06_validacao` (última tarefa do Job). Grava cada execução em `controle.validacoes` e falha a tarefa se uma regra crítica quebrar. Também confere a reconciliação entre camadas (REC-01 eventos Gold = Silver, REC-02 observações Gold = Silver, REC-03 toda geometria ligada ao país). RQ-04 e RQ-08 são avisos: RQ-08 conta também tentativas que depois deram certo.
