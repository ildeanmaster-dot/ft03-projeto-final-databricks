"""O que faz: concentra endereços da API, entidades e caminhos usados pela extração.
O que contém: constantes, sem lógica. Mudar um endereço ou período padrão é aqui.
Resultado esperado: nenhum valor fixo espalhado pelo código."""
from pathlib import Path  # caminhos independentes de sistema operacional

OLINDA = "https://olinda.bcb.gov.br/olinda/servico"  # base das APIs OData do BCB
URL_MOEDAS = f"{OLINDA}/PTAX/versao/v1/odata/Moedas"  # dimensão de moedas da PTAX
URL_COTACAO = (  # função OData da PTAX com parâmetros nomeados
    f"{OLINDA}/PTAX/versao/v1/odata/"
    "CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)"
)
URL_FOCUS_ANUAIS = f"{OLINDA}/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais"  # expectativas anuais do Focus
URL_SGS = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"  # séries temporais do SGS

SERIES_SGS = {432: "selic_meta", 433: "ipca_mensal", 1: "dolar_venda"}  # códigos SGS (A validar na F1)
INDICADORES_FOCUS = ["IPCA", "Selic", "Câmbio"]  # indicadores do Focus ligados às séries do SGS
SGS_SEM_DADOS = "Value(s) not found"  # texto do HTTP 404 do SGS quando a janela não tem valor (visto em 09/12/2026 na série 433)

RAIZ_REPO = Path(__file__).resolve().parents[2]  # pasta raiz do repositório
RAIZ_LANDING = RAIZ_REPO / "dados" / "landing"  # onde a extração grava os JSON (vai para o Git)
PASTA_MANIFESTOS = RAIZ_LANDING / "_manifestos"  # um manifesto por lote extraído

TAMANHO_PAGINA = 1000  # linhas por página no OData ($top)
JANELA_DIAS = 31  # tamanho máximo da janela de datas por chamada
INTERVALO_MIN_S = 0.5  # pausa mínima entre chamadas (a fonte não publica limite)
