# Fonte: NASA EONET v3

Fonte oficial: https://eonet.gsfc.nasa.gov/docs/v3 (lida em 10/12/2026). Sem chave.

## Endpoints usados
| Endpoint | Uso |
|---|---|
| `/api/v3/categories` | dimensão de categorias |
| `/api/v3/sources` | dimensão de fontes |
| `/api/v3/events?status=all&start=AAAA-MM-DD&end=AAAA-MM-DD` | eventos da janela incremental |
| `/api/v3/events?status=open` | eventos ainda abertos, atualizados em toda execução |
| `/api/v3/magnitudes` | unidades de magnitude (consulta) |

## Pontos de atenção
- Sem `status`, a API devolve só eventos abertos. Na carga por janela usar `status=all`.
- `start` e `end` são inclusivos, no formato AAAA-MM-DD.
- Paginação por página ou deslocamento: não documentada. O recorte é feito por janela de datas (ex.: 1 mês por chamada).
- Campos do evento (doc): `id`, `title`, `description`, `link`, `closed`, `categories[]`, `sources[]`, `geometry[]`.
- Em `geometry[]`: data, ponto ou polígono, `magnitudeValue`, `magnitudeUnit`.
- Confirmado no 00e (10/12/2026): evento `categories, closed, description, geometry, id, link, sources, title`; `categories[]` com `id, title`; `sources[]` com `id, url`; `geometry[]` com `coordinates, date, magnitudeUnit, magnitudeValue, type`.
- Dimensões no 00e: `/categories` 13 itens (`description, id, layers, link, title`); `/sources` 33 itens (`id, link, source, title`); `/magnitudes` 11 itens (`description, id, link, name, unit`).
- Limite de taxa: não publicado.

## Testes
| Data | Notebook | Resultado |
|---|---|---|
| 10/12/2026 | 00d | `events` e `categories` com 200 em cerca de 0,5 s |
| 10/12/2026 | 00e | janela `status=all` de 01 a 07/11/2026 e `status=open`: 200 em até 1,1 s; estrutura acima |
