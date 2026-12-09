# Fonte: API do Banco Central (opção A)

Conferência em 09/12/2026 pela documentação pública. **Nenhuma chamada real feita ainda** (o ambiente do Claude não alcança os domínios); a chamada real é a primeira tarefa da F0 no workspace.

| Endpoint | URL base | Parâmetros | Campos (doc) | Fonte |
|---|---|---|---|---|
| PTAX Moedas | `https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/Moedas` | `$format=json` | simbolo, nomeFormatado, tipoMoeda | python-bcb (odata) e portal dadosabertos.bcb.gov.br |
| PTAX CotacaoMoedaPeriodo | `.../PTAX/versao/v1/odata/CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)` | `@moeda`, `@dataInicial`, `@dataFinalCotacao` (MM-DD-AAAA, A validar), `$top`, `$format` | paridadeCompra, paridadeVenda, cotacaoCompra, cotacaoVenda, dataHoraCotacao, tipoBoletim | idem |
| Focus anuais | `https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais` | `$filter`, `$orderby`, `$top`, `$skip`, `$select`, `$format` | Indicador, Data, DataReferencia, Media, Mediana, DesvioPadrao, Minimo, Maximo (doc do Top5); demais A validar | idem |
| SGS | `https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados` | `formato=json`, `dataInicial`, `dataFinal` (DD/MM/AAAA) | data, valor | A validar na doc oficial do SGS |

## A validar na F0/F1
- Rede do serverless para os dois domínios.
- Limite de taxa (não encontrado na doc lida) e limite de linhas por página no Olinda.
- Formato das datas em cada endpoint e se `valor` do SGS vem como texto.
- Limite de janela do SGS por chamada.
- Códigos SGS exatos (IPCA, Selic meta, dólar).
