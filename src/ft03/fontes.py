"""O que faz: sabe chamar cada endpoint do projeto (NASA EONET, NASA POWER, World Bank e fronteiras).
O que contém: recorte em janelas de datas, paginação do World Bank com conferência do total
e a regra de arredondamento dos pontos do POWER. Não usa Spark: tudo aqui é testável no PC.
Resultado esperado: cada função devolve o JSON exatamente como a API mandou."""
from __future__ import annotations

import math  # arredondamento da grade
from datetime import date, timedelta  # janelas de datas
from collections.abc import Iterator  # tipo do gerador
from typing import Any  # tipos

from ft03 import config  # endereços e parâmetros
from ft03.http_client import ClienteHttp, ErroApi  # cliente HTTP do projeto


def janelas(inicio: date, fim: date, dias: int) -> list[tuple[date, date]]:
    """Divide [inicio, fim] em janelas de até `dias` dias, sem buraco e sem sobreposição."""
    if inicio > fim:
        return []  # nada a pedir
    saida, atual = [], inicio  # resultado e começo da janela
    while atual <= fim:
        ate = min(atual + timedelta(days=dias - 1), fim)  # fim da janela, sem passar do fim
        saida.append((atual, ate))  # guarda a janela
        atual = ate + timedelta(days=1)  # próxima começa no dia seguinte
    return saida


def ponto_grade(valor: float, passo: float = config.GRADE_GRAUS) -> float:
    """Arredonda uma coordenada para a grade (regra nossa, ver config.GRADE_GRAUS)."""
    return round(math.floor(valor / passo + 0.5) * passo, 4)  # meio para cima, sem o arredondamento bancário do round


# ---------- NASA EONET ----------
def eonet_categorias(cli: ClienteHttp) -> Any:
    return cli.get_json(f"{config.EONET}/categories")  # 13 categorias no 00e


def eonet_fontes(cli: ClienteHttp) -> Any:
    return cli.get_json(f"{config.EONET}/sources")  # 33 fontes no 00e


def eonet_eventos(cli: ClienteHttp, inicio: date, fim: date) -> Any:
    """Eventos abertos e fechados da janela. Sem status=all a API devolve só os abertos."""
    return cli.get_json(f"{config.EONET}/events",
                        {"status": "all", "start": inicio.isoformat(), "end": fim.isoformat()})  # datas AAAA-MM-DD inclusivas


def eonet_abertos(cli: ClienteHttp) -> Any:
    """Eventos ainda abertos hoje: são atualizados em toda execução (ganham geometria ou fecham)."""
    return cli.get_json(f"{config.EONET}/events", {"status": "open"})


# ---------- NASA POWER ----------
def power_ponto(cli: ClienteHttp, lat: float, lon: float, inicio: date, fim: date) -> Any:
    """Clima diário de um ponto; datas no formato AAAAMMDD."""
    return cli.get_json(config.POWER_DIARIO, {
        "parameters": ",".join(config.POWER_PARAMETROS), "community": config.POWER_COMUNIDADE,
        "latitude": lat, "longitude": lon, "start": f"{inicio:%Y%m%d}", "end": f"{fim:%Y%m%d}", "format": "JSON"})


# ---------- World Bank ----------
def paginas_world_bank(cli: ClienteHttp, url: str, params: dict[str, Any]) -> Iterator[Any]:
    """Percorre page=1..pages e confere se a soma dos registros bate com o total do cabeçalho (RQ-08)."""
    pagina, paginas, lidos, total = 1, 1, 0, None  # controle da paginação
    while pagina <= paginas:
        resposta = cli.get_json(url, {**params, "format": "json", "per_page": config.WB_POR_PAGINA, "page": pagina})
        if not isinstance(resposta, list) or not resposta or "pages" not in resposta[0]:
            raise ErroApi(f"Resposta inesperada do World Bank em {url}: {str(resposta)[:200]}")  # ex.: mensagem de erro
        cabecalho = resposta[0]  # page, pages, per_page, total (às vezes como texto, visto no 00e)
        paginas, total = int(cabecalho["pages"]), int(cabecalho["total"])  # converte para inteiro
        lidos += len(resposta[1] or []) if len(resposta) > 1 else 0  # registros desta página
        yield resposta  # devolve a página inteira, intacta
        pagina += 1  # próxima página
    if total is not None and lidos != total:
        raise ErroApi(f"World Bank devolveu {lidos} registros e o cabeçalho diz {total} em {url}")  # paginação incompleta


def wb_paises(cli: ClienteHttp) -> Iterator[Any]:
    return paginas_world_bank(cli, f"{config.WORLD_BANK}/country", {})  # 296 registros no 00e (inclui agregados)


def wb_indicador(cli: ClienteHttp, codigo: str, ano_inicio: int, ano_fim: int) -> Iterator[Any]:
    return paginas_world_bank(cli, f"{config.WORLD_BANK}/country/all/indicator/{codigo}",
                              {"date": f"{ano_inicio}:{ano_fim}"})  # todos os países no recorte de anos


# ---------- Referência ----------
def fronteiras_paises(cli: ClienteHttp) -> Any:
    return cli.get_json(config.URL_FRONTEIRAS)  # GeoJSON do Natural Earth (838 KB no 00e)
