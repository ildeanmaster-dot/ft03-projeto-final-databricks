"""O que faz: faz GET na API com timeout, retentativas e pausa mínima entre chamadas.
O que contém: a classe ClienteHttp e a exceção ErroApi.
Resultado esperado: 429, 5xx e falhas de conexão são repetidos com espera crescente;
4xx (exceto 429) falha na hora, porque repetir não corrige parâmetro errado."""
from __future__ import annotations  # permite anotações modernas no Python 3.10+

import logging  # registro de cada tentativa
import random  # jitter para não sincronizar retentativas
import time  # pausas e medição
from typing import Any  # tipo genérico do JSON
from urllib.parse import quote, urlencode  # monta a consulta com %20 no espaço

import requests  # cliente HTTP

log = logging.getLogger(__name__)  # logger do módulo
STATUS_REPETIVEIS = {429, 500, 502, 503, 504}  # erros temporários


class ErroApi(RuntimeError):
    """Falha definitiva ao chamar a API (já esgotadas as tentativas ou erro não repetível)."""


class ClienteHttp:
    """Cliente HTTP único do projeto: toda chamada à API passa por aqui."""

    def __init__(self, sessao: requests.Session | None = None, tentativas: int = 5,
                 espera_base_s: float = 1.0, intervalo_min_s: float = 0.5,
                 timeout: tuple[float, float] = (10, 60), dormir=time.sleep) -> None:
        self.sessao = sessao or requests.Session()  # reaproveita conexões
        self.tentativas = tentativas  # máximo de tentativas por chamada
        self.espera_base_s = espera_base_s  # espera da 1ª retentativa
        self.intervalo_min_s = intervalo_min_s  # pausa mínima entre chamadas
        self.timeout = timeout  # (conexão, leitura) em segundos
        self.dormir = dormir  # injetável para testes rodarem sem esperar
        self._ultima = 0.0  # momento da última chamada
        self.chamadas: list[dict[str, Any]] = []  # registro para o manifesto

    def _respeitar_intervalo(self) -> None:
        falta = self.intervalo_min_s - (time.monotonic() - self._ultima)  # quanto falta para a pausa mínima
        if falta > 0:
            self.dormir(falta)  # espera o restante

    def _espera(self, tentativa: int, resposta: requests.Response | None) -> float:
        if resposta is not None and resposta.headers.get("Retry-After", "").isdigit():
            return float(resposta.headers["Retry-After"])  # a API disse quanto esperar
        return self.espera_base_s * 2 ** (tentativa - 1) + random.uniform(0, 0.5)  # backoff exponencial com jitter

    def get_json(self, url: str, params: dict[str, Any] | None = None) -> Any:
        """Faz GET e devolve o JSON; levanta ErroApi se não conseguir."""
        consulta = urlencode(params, quote_via=quote) if params else None  # espaço vira %20: a Olinda recusa '+' (HTTP 400)
        for tentativa in range(1, self.tentativas + 1):  # 1, 2, ..., tentativas
            self._respeitar_intervalo()  # não martela a API
            inicio = time.monotonic()  # mede a duração
            resposta = None  # sem resposta até o GET voltar
            try:
                resposta = self.sessao.get(url, params=consulta, timeout=self.timeout)  # chamada real
                self._ultima = time.monotonic()  # marca o fim da chamada
                self.chamadas.append({"url": url, "params": params, "status": resposta.status_code,
                                      "tentativa": tentativa, "segundos": round(self._ultima - inicio, 3)})  # auditoria
                if resposta.status_code == 200:
                    return resposta.json()  # sucesso
                if resposta.status_code not in STATUS_REPETIVEIS:
                    raise ErroApi(f"HTTP {resposta.status_code} não repetível: {resposta.text[:200]}")  # 4xx: parâmetro errado
                log.warning("HTTP %s em %s (tentativa %s)", resposta.status_code, url, tentativa)  # erro temporário
            except (requests.ConnectionError, requests.Timeout) as erro:
                self._ultima = time.monotonic()  # conta a falha como chamada
                self.chamadas.append({"url": url, "params": params, "status": None, "tentativa": tentativa,
                                      "erro": type(erro).__name__})  # auditoria da falha de rede
                log.warning("%s em %s (tentativa %s)", type(erro).__name__, url, tentativa)  # falha de rede
            except ValueError as erro:  # corpo 200 que não é JSON
                raise ErroApi(f"Resposta não é JSON válido: {erro}") from erro
            if tentativa < self.tentativas:
                self.dormir(self._espera(tentativa, resposta))  # espera antes de tentar de novo
        raise ErroApi(f"Esgotadas {self.tentativas} tentativas em {url}")  # desistiu
