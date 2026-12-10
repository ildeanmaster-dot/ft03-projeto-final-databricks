# Parâmetros

| Nome | Padrão | Uso |
|---|---|---|
| catalogo | ft03_final | catálogo de todos os objetos |
| fonte | (por tarefa) | `eonet`, `power` ou `world_bank` no notebook de ingestão e no de Bronze |
| data_inicio | vazio (usa watermark) | início da janela |
| data_fim | vazio (hoje) | fim da janela |
| modo_carga | incremental | `incremental` usa watermark; `reprocessar` usa a janela informada |
| max_pontos_power | 50 no widget; 200 no `01d` à mão | limite de pontos pedidos ao POWER por execução (recorte da D-14: cerca de 1.380 pontos no total) |
