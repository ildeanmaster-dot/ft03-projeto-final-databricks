# ADR-008: Extração do BCB fora do serverless

- Status: **Revogada pela [ADR-011](ADR-011-ingestao-no-serverless.md) em 10/12/2026**
- Data: 09/12/2026

## Contexto
Teste em 09/12/2026 (notebook `00_teste_conectividade`): no serverless da Free Edition, `olinda.bcb.gov.br`, `api.bcb.gov.br`, `brasilapi.com.br` e `servicodados.ibge.gov.br` falham com `NameResolutionError` (DNS bloqueado). Responderam 200: `pypi.org` e os 5 domínios da Open-Meteo testados (`archive-api`, `geocoding-api`, `api`, `air-quality-api`, `flood-api`). A Open-Meteo era a alternativa 100% no Databricks; o Freitas preferiu manter o BCB. Fóruns da Databricks dizem que a Free Edition libera só uma lista não publicada de domínios confiáveis.

Segundo teste (00b, OB-10): também falham no DNS a porta 80 do Olinda, www/www3/dadosabertos do BCB, Ipeadata e SIDRA. Não há caminho oficial do BCB alcançável pela Free Edition.

## Decisão
Manter a API do BCB. A extração (cliente HTTP, retry, paginação, watermark) roda no computador do Freitas com o mesmo pacote `src/ft03` e grava o JSON bruto na mesma estrutura da landing (`entidade/ano=/mes=/dia=`). O envio ao volume `landing.raw` é feito com `databricks fs cp`. Bronze, Silver, Gold, manutenção Delta e validação rodam no Job do Databricks.

## Consequências
- A ingestão não é uma tarefa do Job; o Job começa na Bronze. A watermark fica num arquivo de controle no próprio volume, lido pela extração local antes de chamar a API.
- O notebook `01_ingestao_api` continua no repositório e chama o mesmo código: se o domínio for liberado, a ingestão volta para dentro do Job sem reescrever nada.
- Opção a avaliar: gatilho de chegada de arquivo (file arrival trigger) no volume para disparar o Job depois do upload (testado em Free Edition em set/2026, skill databricks-lab-free-edition).
- O bloqueio e o teste entram na apresentação como evidência de diagnóstico.
