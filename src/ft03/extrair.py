"""O que faz: extrai as 4 entidades do BCB e grava na landing local, com manifesto do lote.
O que contém: uma função por entidade, janelas de data, paginação OData e o comando de linha.
Resultado esperado: dados/landing/<entidade>/ano=/mes=/dia=/*.json + dados/landing/_manifestos/<lote>.json.
Uso: python -m ft03.extrair --data-fim 2026-12-08 [--data-inicio 2026-01-01] [--modo incremental|reprocessar]"""
from __future__ import annotations

import argparse  # parâmetros de linha de comando
import logging  # mensagens de progresso
from datetime import date, datetime, timedelta, timezone  # datas e horário UTC
from pathlib import Path  # caminhos
from typing import Any, Iterator  # tipos

from ft03 import config  # endereços e constantes
from ft03.controle import gravar_manifesto, watermarks  # manifesto e watermark
from ft03.http_client import ClienteHttp, ErroApi  # GET resiliente e sua exceção
from ft03.landing import gravar_json  # gravação do JSON bruto

log = logging.getLogger("ft03.extrair")  # logger do comando


def janelas(inicio: date, fim: date, dias: int) -> Iterator[tuple[date, date]]:
    """Divide [inicio, fim] em janelas de no máximo `dias` dias."""
    atual = inicio  # começo da janela
    while atual <= fim:
        ate = min(atual + timedelta(days=dias - 1), fim)  # fim da janela, sem passar do fim pedido
        yield atual, ate
        atual = ate + timedelta(days=1)  # próxima janela começa no dia seguinte


def extrair_moedas(cli: ClienteHttp, raiz: Path, agora: datetime) -> tuple[list[dict], list[str]]:
    """Dimensão pequena: carga completa a cada lote. Devolve arquivos e símbolos."""
    dados = cli.get_json(config.URL_MOEDAS, {"$format": "json"})  # lista completa
    arq = gravar_json(raiz, "moedas", agora, "p0001", dados)  # grava a resposta bruta
    arq["linhas"] = len(dados.get("value", []))  # linhas no envelope OData
    simbolos = [m["simbolo"] for m in dados.get("value", [])]  # moedas para extrair cotações
    return [arq], simbolos


def extrair_cotacoes(cli: ClienteHttp, raiz: Path, agora: datetime, moedas: list[str],
                     inicio: date, fim: date) -> list[dict]:
    """Fato: uma chamada por moeda e janela de datas (formato MM-DD-AAAA na PTAX)."""
    arquivos = []  # registros para o manifesto
    for moeda in moedas:  # relação dimensão -> fato
        for n, (de, ate) in enumerate(janelas(inicio, fim, config.JANELA_DIAS), start=1):  # janelas de 31 dias
            params = {"@moeda": f"'{moeda}'", "@dataInicial": f"'{de:%m-%d-%Y}'",
                      "@dataFinalCotacao": f"'{ate:%m-%d-%Y}'", "$format": "json"}  # parâmetros da função OData
            dados = cli.get_json(config.URL_COTACAO, params)  # chamada
            conteudo = {"moeda": moeda, "dados": dados}  # a linha da PTAX não traz a moeda (OB-16): vai junto, resposta intacta em "dados" (D-10)
            arq = gravar_json(raiz, "cotacoes_ptax", agora, f"{moeda}_j{n:03d}", conteudo)  # um arquivo por moeda e janela
            arq["linhas"] = len(dados.get("value", []))  # linhas devolvidas
            arquivos.append(arq)
    return arquivos


def extrair_focus(cli: ClienteHttp, raiz: Path, agora: datetime, inicio: date, fim: date) -> list[dict]:
    """Fato com volume alto: $filter por indicador e data, paginação $top/$skip até página incompleta."""
    filtro_ind = " or ".join(f"Indicador eq '{i}'" for i in config.INDICADORES_FOCUS)  # indicadores de interesse
    filtro = f"({filtro_ind}) and Data ge '{inicio:%Y-%m-%d}' and Data le '{fim:%Y-%m-%d}'"  # recorte incremental
    arquivos, pagina = [], 0  # acumuladores
    while True:
        params = {"$filter": filtro, "$orderby": "Data", "$top": config.TAMANHO_PAGINA,
                  "$skip": pagina * config.TAMANHO_PAGINA, "$format": "json"}  # página atual
        dados = cli.get_json(config.URL_FOCUS_ANUAIS, params)  # chamada
        linhas = len(dados.get("value", []))  # tamanho da página
        if linhas == 0:
            break  # acabou
        arq = gravar_json(raiz, "expectativas_focus", agora, f"p{pagina + 1:04d}", dados)  # grava a página
        arq["linhas"] = linhas
        arquivos.append(arq)
        if linhas < config.TAMANHO_PAGINA:
            break  # última página
        pagina += 1  # próxima página
    return arquivos


def extrair_sgs(cli: ClienteHttp, raiz: Path, agora: datetime, inicio: date, fim: date) -> list[dict]:
    """Fato realizado: uma chamada por série e janela (formato DD/MM/AAAA no SGS)."""
    arquivos = []
    for codigo, nome in config.SERIES_SGS.items():  # cada série
        for n, (de, ate) in enumerate(janelas(inicio, fim, 365), start=1):  # janelas de 1 ano
            params = {"formato": "json", "dataInicial": f"{de:%d/%m/%Y}", "dataFinal": f"{ate:%d/%m/%Y}"}
            try:
                dados = cli.get_json(config.URL_SGS.format(codigo=codigo), params)  # lista [{data, valor}]
            except ErroApi as erro:
                if config.SGS_SEM_DADOS not in str(erro):
                    raise  # qualquer outro erro continua sendo falha do lote
                dados = []  # janela sem valor na série (ex.: IPCA mensal em janela curta): 0 linhas
            arq = gravar_json(raiz, "series_sgs", agora, f"{codigo}_j{n:03d}", {"codigo": codigo, "nome": nome, "dados": dados})  # guarda o código junto, a resposta fica intacta em "dados"
            arq["linhas"] = len(dados)
            arquivos.append(arq)
    return arquivos


def executar(data_inicio: date | None, data_fim: date, modo: str, raiz: Path = config.RAIZ_LANDING,
             cli: ClienteHttp | None = None) -> dict[str, Any]:
    """Roda um lote completo e grava o manifesto (também em caso de falha)."""
    cli = cli or ClienteHttp(intervalo_min_s=config.INTERVALO_MIN_S)  # cliente único
    agora = datetime.now(timezone.utc).replace(microsecond=0)  # data de extração em UTC
    lote_id = f"{agora:%Y%m%dT%H%M%SZ}"  # identificador do lote
    marcas = watermarks(raiz / "_manifestos")  # última data por entidade
    padrao = data_inicio or date(data_fim.year - 1, 1, 1)  # sem watermark nem início: desde 1º/jan do ano anterior

    def inicio_de(entidade: str) -> date:
        if modo == "reprocessar" or entidade not in marcas:
            return data_inicio or padrao  # janela informada
        return marcas[entidade] - timedelta(days=1)  # 1 dia de sobreposição; o MERGE na Silver evita duplicata

    manifesto: dict[str, Any] = {"lote_id": lote_id, "extraido_em_utc": agora.isoformat(), "modo": modo,
                                 "status": "falha", "entidades": {}}  # começa como falha
    try:
        arqs, simbolos = extrair_moedas(cli, raiz, agora)
        manifesto["entidades"]["moedas"] = {"data_inicio": data_fim.isoformat(), "data_fim": data_fim.isoformat(), "arquivos": arqs}
        for entidade, funcao in [("cotacoes_ptax", lambda i: extrair_cotacoes(cli, raiz, agora, simbolos, i, data_fim)),
                                 ("expectativas_focus", lambda i: extrair_focus(cli, raiz, agora, i, data_fim)),
                                 ("series_sgs", lambda i: extrair_sgs(cli, raiz, agora, i, data_fim))]:
            ini = inicio_de(entidade)  # janela incremental da entidade
            log.info("%s: %s a %s", entidade, ini, data_fim)
            manifesto["entidades"][entidade] = {"data_inicio": ini.isoformat(), "data_fim": data_fim.isoformat(),
                                                "arquivos": funcao(ini)}
        manifesto["status"] = "sucesso"  # só chega aqui se tudo deu certo
    except Exception as erro:
        manifesto["erro"] = f"{type(erro).__name__}: {erro}"  # registra a causa
        raise
    finally:
        manifesto["chamadas_http"] = len(cli.chamadas)  # total de chamadas
        manifesto["retentativas"] = sum(1 for c in cli.chamadas if c["tentativa"] > 1)  # quantas foram repetição
        gravar_manifesto(raiz / "_manifestos", manifesto)  # grava sempre, com sucesso ou falha
    return manifesto


def main() -> None:
    p = argparse.ArgumentParser(description="Extrai a API do BCB para a landing local.")
    p.add_argument("--data-inicio", type=date.fromisoformat, default=None, help="AAAA-MM-DD; vazio usa a watermark")
    p.add_argument("--data-fim", type=date.fromisoformat, default=date.today() - timedelta(days=1), help="AAAA-MM-DD; padrão ontem")
    p.add_argument("--modo", choices=["incremental", "reprocessar"], default="incremental")
    a = p.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    m = executar(a.data_inicio, a.data_fim, a.modo)
    total = {e: sum(f["linhas"] for f in i["arquivos"]) for e, i in m["entidades"].items()}  # linhas por entidade
    print(f"Lote {m['lote_id']}: {m['status']}, {m['chamadas_http']} chamadas, linhas {total}")


if __name__ == "__main__":
    main()
