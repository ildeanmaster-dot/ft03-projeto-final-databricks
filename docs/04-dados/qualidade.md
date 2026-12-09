# Regras de qualidade

| ID | Camada | Regra | Ação se falhar |
|---|---|---|---|
| RQ-01 | Silver | chave de negócio sem nulo | descarta a linha e conta |
| RQ-02 | Silver | chave de negócio única após MERGE | falha a tarefa |
| RQ-03 | Silver | cotação compra e venda > 0 e venda >= compra | descarta e conta |
| RQ-04 | Silver | data dentro da janela pedida | descarta e conta |
| RQ-05 | Gold | toda cotação tem moeda em `dim_moeda` | falha a tarefa |
| RQ-06 | Ingestão | cobertura: dias úteis da janela presentes na PTAX | aviso |

Cada regra terá um teste negativo (dado propositalmente ruim) antes da entrega.
