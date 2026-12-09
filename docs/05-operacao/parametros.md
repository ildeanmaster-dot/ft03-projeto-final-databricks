# Parâmetros

| Nome | Padrão | Uso |
|---|---|---|
| catalogo | ft03_final | catálogo de todos os objetos |
| data_inicio | vazio (usa watermark) | início da janela |
| data_fim | vazio (hoje) | fim da janela |
| modo_carga | incremental | `incremental` usa watermark; `reprocessar` usa a janela informada |
