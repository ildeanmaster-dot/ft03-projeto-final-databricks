# Dicionário de dados: Bronze

Notebook `02_bronze`. Uma tabela Delta gerenciada por entidade em `ft03_final.bronze`, gravada em append. **Grão: uma linha por arquivo da Landing** (cada arquivo é um objeto JSON; as listas continuam aninhadas e só são abertas na Silver). Só entram arquivos registrados em `controle.arquivos` que ainda não estão na tabela (comparação por `_arquivo_nome`), então rodar de novo sem lote novo grava 0 linhas.

## Colunas de auditoria (todas as tabelas)
| Coluna | Tipo | Origem | Descrição |
|---|---|---|---|
| `_arquivo_origem` | string | Cálculo (`_metadata.file_path`) | caminho completo do arquivo no volume `landing.raw` |
| `_arquivo_nome` | string | Cálculo | só o nome do arquivo; chave de idempotência |
| `_lote_id` | string | Cálculo (nome do arquivo, padrão `_AAAAMMDDTHHMMSSZ_`) | lote da ingestão que gravou o arquivo |
| `_ingestao_ts` | timestamp | Cálculo (`current_timestamp()`) | quando a linha entrou na Bronze |

## Tabelas
| Tabela | Leitura | Colunas de dado (como na fonte) | Por quê |
|---|---|---|---|
| `eonet_categorias` | JSON, schema inferido | `title`, `description`, `link`, `categories[]` (lidos na Silver: `id`, `title`, `description`, `link`; demais campos ficam como vieram) | objeto pequeno e estável |
| `eonet_fontes` | JSON, schema inferido | `title`, `description`, `link`, `sources[]` (lidos na Silver: `id`, `title`, `source`, `link`) | idem |
| `eonet_eventos` | JSON, **schema explícito** | `title`, `description`, `link`, `events[]` com `id`, `title`, `description`, `link`, `closed`, `categories[]` (`id`, `title`), `sources[]` (`id`, `url`), `geometry[]` (`magnitudeValue`, `magnitudeUnit`, `date`, `type`, `coordinates`) | `coordinates` fica em texto: Point é `[lon, lat]` e Polygon é lista de anéis; sem schema o tipo mudava conforme o lote (OB-25) |
| `power_clima_diario` | JSON, **schema explícito** | `type`, `geometry` (`type`, `coordinates[]`), `properties.parameter` (mapa parâmetro > mapa data AAAAMMDD > valor), `header` (`fill_value`, `time_standard`), `messages[]`, `parameters` (mapa com `units`, `longname`) | sem schema cada dia viraria uma coluna; as datas ficam como chaves de mapa |
| `wb_paises` | texto inteiro + `from_json` | `cabecalho` (`page`, `pages`, `per_page`, `total`, `sourceid`, `lastupdated`), `registros[]` (`id`, `iso2Code`, `name`, `region`, `adminregion`, `incomeLevel`, `lendingType`, `capitalCity`, `longitude`, `latitude`) | a resposta é `[cabeçalho, [registros]]`, tipos diferentes no mesmo array |
| `wb_indicadores` | texto inteiro + `from_json` | `cabecalho` (idem), `registros[]` (`indicator` {`id`, `value`}, `country` {`id`, `value`}, `countryiso3code`, `date`, `value`, `unit`, `obs_status`, `decimal`) | idem |
| `referencia_paises` | JSON, schema inferido | GeoJSON `FeatureCollection` do Natural Earth 1:110m (`features[]` com `properties` e `geometry`) | carga única de referência |

Todas as colunas de dado são **Origem** (vêm da API sem alteração de valor). As de auditoria são **Cálculo**. Nenhuma coluna da Bronze é inferida.

Comentário de tabela no Unity Catalog: `Bronze de <entidade>: JSON da Landing como chegou, com _arquivo_origem, _arquivo_nome, _lote_id e _ingestao_ts`.
