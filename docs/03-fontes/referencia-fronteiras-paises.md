# Referência: fronteiras de países (Natural Earth)

Uso proposto na [ADR-012](../02-arquitetura/adr/ADR-012-ligacao-evento-pais.md).

- Arquivo previsto: `https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson`.
- Confirmado no 00e (10/12/2026): 200 em 0,08 s, 838.726 bytes, 177 features, geometria `MultiPolygon` no primeiro país.
- Colunas úteis vistas no 00e: `ISO_A3`, `ISO_A3_EH`, `ADM0_A3`, `WB_A3` (código do World Bank), `NAME`, `NAME_PT`, `CONTINENT`, `REGION_WB`, `INCOME_GRP`, `POP_EST`.
- Chave de ligação com o World Bank: candidata `WB_A3`. Quantos países casam com `id` do `/country`: A validar na Silver.
- Host raw.githubusercontent.com: 200 no serverless (00d, 10/12/2026).
- Licença: A validar na página oficial do Natural Earth antes do uso.
- Carga: uma vez, para o volume `landing.raw/referencia_paises/`. Só é baixado de novo se o Job receber `modo_carga=reprocessar`.
