"""O que faz: concentra endereços das APIs, parâmetros fixos e valores padrão da ingestão.
O que contém: constantes, sem lógica. Mudar um endereço, um indicador ou a carga inicial é aqui.
Resultado esperado: nenhum valor fixo espalhado pelos notebooks.
Fontes conferidas em 10/12/2026 (notebook 00e): todas responderam 200 no serverless."""
from datetime import date  # datas de carga inicial

EONET = "https://eonet.gsfc.nasa.gov/api/v3"  # NASA EONET v3 (eventos naturais)
POWER_DIARIO = "https://power.larc.nasa.gov/api/temporal/daily/point"  # NASA POWER, dado diário por ponto
WORLD_BANK = "https://api.worldbank.org/v2"  # World Bank Indicators v2
URL_FRONTEIRAS = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/"
                  "geojson/ne_110m_admin_0_countries.geojson")  # polígonos de países (177 features no 00e)

POWER_PARAMETROS = ["T2M", "T2M_MAX", "T2M_MIN", "PRECTOTCORR", "WS10M", "RH2M"]  # todos aceitos no 00e (limite da fonte: 20)
POWER_COMUNIDADE = "AG"  # comunidade usada no 00e
POWER_VALOR_AUSENTE = -999.0  # header.fill_value visto no 00e
POWER_DIAS_ANTES = 30  # clima dos 30 dias antes do evento, para comparar (PN-03)
POWER_CATEGORIAS_COMPLETAS = ["severeStorms", "seaLakeIce", "floods", "volcanoes"]  # regra nossa (D-14): 1ª observação de todo evento destas categorias
POWER_FRACAO_INCENDIOS = 0.017  # regra nossa (D-14): amostra fixa de incêndios pelo hash do evento; 0,017 x 17.614 eventos = cerca de 300 (0,05 deu 890, OB-29); estável quando chegam eventos novos
GRADE_GRAUS = 0.5  # regra nossa: coordenada arredondada para 0,5 grau antes de pedir o POWER (evita pedir o mesmo lugar várias vezes)

WB_INDICADORES = {"SP.POP.TOTL": "populacao", "NY.GDP.PCAP.CD": "pib_per_capita_usd"}  # códigos conferidos no 00e
WB_POR_PAGINA = 400  # per_page testado no 00e
WB_ANO_INICIAL = 2015  # regra nossa: recorte de anos dos indicadores

CARGA_INICIAL_EONET = date(2025, 1, 1)  # regra nossa: primeira carga de eventos (ajustável pelo widget data_inicio)
JANELA_EONET_DIAS = 31  # uma chamada por mês de eventos
SOBREPOSICAO_EONET_DIAS = 7  # eventos recentes ganham geometria e fecham depois; o MERGE evita duplicata

INTERVALO_MIN_S = 0.5  # pausa mínima entre chamadas: nenhuma das fontes publica limite de taxa
USER_AGENT = "ft03-projeto-final-estudo"  # identifica o projeto sem dado pessoal
