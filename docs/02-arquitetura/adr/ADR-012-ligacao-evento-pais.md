# ADR-012: Ligação do evento com o país

- Status: **Proposta**, depende do notebook 00e
- Data: 10/12/2026

## Contexto
- O EONET devolve coordenadas do evento, mas não o país.
- O World Bank organiza os indicadores por país (código ISO de 3 letras).
- Atribuir país pelo título do evento seria inferência, o que é proibido pela regra do projeto.

## Opções
| Opção | Como funciona | Situação |
|---|---|---|
| **A. Polígonos de países (proposta)** | Arquivo GeoJSON de fronteiras do Natural Earth, baixado uma vez de raw.githubusercontent para o volume. O país vem de `st_contains(polígono, st_point(lon, lat))` em SQL | Host testado com 200 no 00d. Nome do arquivo, colunas (código ISO) e funções ST no serverless: A validar no 00e |
| B. Geocodificação reversa no Nominatim | Uma chamada por coordenada | Descartada: a política de uso desencoraja fortemente chamadas periódicas e consultas sistemáticas, e limita a 1 por segundo (operations.osmfoundation.org/policies/nominatim, lida em 10/12/2026) |
| C. Sem país | World Bank só como contexto global | Plano B se a opção A falhar |

## Regras
- Evento no mar ou fora de qualquer polígono fica com país nulo e aparece como "Sem país" na Gold. Nunca é atribuído ao país mais próximo.
- Evento com várias geometrias usa a primeira geometria para o país. Essa é uma regra nossa, documentada; a lista completa de pontos fica na Silver.
- A licença do Natural Earth precisa ser confirmada na página oficial antes do uso (A validar).
