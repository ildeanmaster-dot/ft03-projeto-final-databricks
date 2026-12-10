# ADR-012: Ligação do evento com o país

- Status: **Aceita** em 10/12/2026 pelo Freitas (D-13). Pré-requisitos confirmados no 00e: arquivo, colunas `ISO_A3` e `WB_A3`, `st_contains` devolveu `true` (OB-20 e OB-24)
- Data: 10/12/2026

## Contexto
- O EONET devolve coordenadas do evento, mas não o país.
- O World Bank organiza os indicadores por país (código ISO de 3 letras).
- Atribuir país pelo título do evento seria inferência, o que é proibido pela regra do projeto.

## Opções
| Opção | Como funciona | Situação |
|---|---|---|
| **A. Polígonos de países (escolhida)** | Arquivo GeoJSON de fronteiras do Natural Earth, baixado uma vez de raw.githubusercontent para o volume. O país vem de `st_contains(polígono, st_point(lon, lat))` em SQL | Host testado com 200 no 00d. Arquivo com 177 países e colunas `ISO_A3`, `WB_A3` (OB-20). `st_contains` funcionou no serverless (OB-24) |
| B. Geocodificação reversa no Nominatim | Uma chamada por coordenada | Descartada: a política de uso desencoraja fortemente chamadas periódicas e consultas sistemáticas, e limita a 1 por segundo (operations.osmfoundation.org/policies/nominatim, lida em 10/12/2026) |
| C. Sem país | World Bank só como contexto global | Plano B se a opção A falhar |

## Regras
- Evento no mar ou fora de qualquer polígono fica com país nulo e aparece como "Sem país" na Gold. Nunca é atribuído ao país mais próximo.
- Geometria Polygon é ligada pelo ponto médio dos vértices do anel externo (mesma regra da `silver.eonet_geometrias`).
- Cada geometria recebe o seu país em `silver.eonet_geometria_pais`; ponto dentro de dois polígonos (fronteira) fica com o menor `ADM0_A3` (regra nossa, determinística).
- Evento com várias geometrias usa a primeira geometria para o país. Essa é uma regra nossa, documentada; a lista completa de pontos fica na Silver.
- A licença do Natural Earth precisa ser confirmada na página oficial antes do uso (A validar).
