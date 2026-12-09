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
