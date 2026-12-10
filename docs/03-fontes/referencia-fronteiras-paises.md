# Referência: fronteiras de países (Natural Earth)

Uso proposto na [ADR-012](../02-arquitetura/adr/ADR-012-ligacao-evento-pais.md).

- Arquivo previsto: `https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson`.
- Confirmado em 10/12/2026 só um arquivo vizinho no mesmo repositório (`ne_110m_land.geojson`).
- O arquivo dos países, as colunas e o código ISO: A validar no 00e (P-11).
- Host raw.githubusercontent.com: 200 no serverless (00d, 10/12/2026).
- Licença: A validar na página oficial do Natural Earth antes do uso.
- Carga: uma vez, para o volume `landing.raw/referencia_paises/`. Só é baixado de novo se o Job receber `modo_carga=reprocessar`.
