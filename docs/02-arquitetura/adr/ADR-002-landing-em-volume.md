# ADR-002: Landing em volume UC particionado por data de extração

- Status: Aceita
- Data: 09/12/2026

## Contexto
O enunciado exige persistir o JSON bruto por entidade e ano/mês/dia de extração.

## Decisão
Volume `landing.raw` com caminho `/{entidade}/ano=AAAA/mes=MM/dia=DD/`. Nome do arquivo com timestamp UTC e número da página.

## Consequências
Rastreabilidade e reprocessamento sem chamar a API. O formato `chave=valor` permite ler a partição como coluna.
