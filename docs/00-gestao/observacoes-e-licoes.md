# Observações e lições

Lições trazidas dos projetos anteriores (Desafio Python e Sismos x Clima):

| ID | Lição |
|---|---|
| OB-01 | Testar a rede do serverless para cada domínio antes de codar |
| OB-02 | API pode truncar resposta com HTTP 200: validar cobertura do período pedido |
| OB-03 | Limpar a landing do período antes de reprocessar evitou contagem errada na bronze (sismos, DT-09); aqui a solução preferida é watermark + MERGE |
| OB-04 | Parâmetros no nível do Job e `base_parameters` na tarefa não coexistem |
| OB-05 | Na Git folder do Databricks: editar só no computador; no workspace só Pull e executar |
| OB-06 | Repositório público sem notas de fala; falas ficam fora do Git |
| OB-07 | 09/12/2026: no serverless da Free Edition, os 4 endpoints do BCB (olinda e api.bcb) deram ConnectionError em menos de 0,3 s. Fóruns da Databricks dizem que a Free Edition só libera uma lista de domínios confiáveis, que não é publicada |
| OB-08 | 09/12/2026: o primeiro Pull deu conflito (Updated upstream x Stashed changes) porque o Databricks regravou o notebook ao rodar, acrescentando o bloco `# /// script` e tirando a quebra de linha final. Os notebooks .py passam a ser gravados já nesse formato (mesma lição do Sismos x Clima) |
| OB-09 | 09/12/2026: teste com 12 endpoints no serverless da Free Edition. DNS bloqueado (`NameResolutionError`): olinda.bcb.gov.br, api.bcb.gov.br, brasilapi.com.br, servicodados.ibge.gov.br. HTTP 200: pypi.org e Open-Meteo (archive-api, geocoding-api, api, air-quality-api, flood-api) |
| OB-10 | 09/12/2026, notebook `00b_diagnostico_rede`: `socket.getaddrinfo` falha (gaierror) para olinda.bcb.gov.br (porta 80 e 443), api.bcb.gov.br, www.bcb.gov.br, www3.bcb.gov.br, dadosabertos.bcb.gov.br, www.ipeadata.gov.br e apisidra.ibge.gov.br. Open-Meteo resolve e responde 200. O bloqueio é no DNS, não depende de porta nem de protocolo. Nenhum contorno (IP direto, DNS alternativo, proxy de terceiros) foi tentado, por ser controle de segurança da plataforma |
| OB-11 | 09/12/2026, primeira extração no Windows: o Focus devolveu HTTP 400 "The URI is malformed". Testado: o mesmo `$filter` dá 200 com o espaço como `%20` e 400 com `+`, que é o que o `requests` faz por padrão; o `$` codificado como `%24` não atrapalha. O cliente HTTP passou a montar a consulta com `urlencode(..., quote_via=quote)`; teste `test_espaco_vai_como_20_e_nao_como_mais` |
| OB-12 | 09/12/2026: o SGS devolve HTTP 404 "Value(s) not found" (e não lista vazia) quando a janela não tem valor. Visto na série 433 (IPCA mensal) em 01 a 08/12/2026; em 01/10 a 08/12/2026 a mesma série devolveu 1 linha (01/10/2026). Só esse texto de 404 vira 0 linhas (`config.SGS_SEM_DADOS`); qualquer outro erro continua sendo falha do lote. Dois testes em `test_extrair.py` |
| OB-13 | 09/12/2026: o pytest falhou em 2 testes com `PermissionError` em `C:\Users\ildea\AppData\Local\Temp\pytest-of-ildea` (pasta de 03/12 que nem a conta do Freitas consegue ler; causa A validar). Contorno: `addopts = "--basetemp=.pytest_tmp"` no `pyproject.toml` e `.pytest_tmp/` no `.gitignore` |
| OB-14 | 09/12/2026, lote `20261209T231539Z`: sucesso, 252 chamadas (uma por arquivo), 0 retentativas, 7,4 MB. Moedas 10, cotações PTAX 24.170, Focus 14.488, SGS 1.214 linhas. A PTAX tem 10 moedas e 23 janelas de 31 dias cada |
| OB-15 | 09/12/2026: Focus paginado com `$orderby=Data` (tem empates). Conferido: nova busca com ordem total (`Data,Indicador,DataReferencia,baseCalculo`) devolveu exatamente as mesmas 14.488 chaves, sem faltar nem sobrar linha. O `/$count` do Focus responde 403, não serve para conferir o total |
| OB-16 | 09/12/2026: as linhas da PTAX (`CotacaoMoedaPeriodo`) não trazem o símbolo da moeda, nem no envelope (`@odata.context` não cita a moeda). A moeda só existe no nome do arquivo. O SGS já grava o código junto da resposta. Decisão sobre a PTAX: pendência P-07 |
