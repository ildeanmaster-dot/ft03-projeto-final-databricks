"""O que faz: faz GET nas APIs com timeout, retentativas e pausa mínima entre chamadas.
O que contém: a classe ClienteHttp e a exceção ErroApi.
Resultado esperado: 429, 5xx, falhas de conexão e resposta 200 que não é JSON são repetidos
com espera crescente; 4xx (exceto 429) falha na hora, porque repetir não corrige parâmetro errado."""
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
    """Cliente HTTP único do projeto: toda chamada às APIs passa por aqui."""

    def __init__(self, sessao: requests.Session | None = None, tentativas: int = 5,
                 espera_base_s: float = 1.0, intervalo_min_s: float = 0.5,
                 timeout: tuple[float, float] = (10, 60), dormir=time.sleep,
                 user_agent: str | None = None) -> None:
        self.sessao = sessao or requests.Session()  # reaproveita conexões
        if user_agent and hasattr(self.sessao, "headers"):
            self.sessao.headers["User-Agent"] = user_agent  # identifica o projeto (sem dado pessoal)
        self.tentativas = tentativas  # máximo de tentativas por chamada
        self.espera_base_s = espera_base_s  # espera da 1ª retentativa
        self.intervalo_min_s = intervalo_min_s  # pausa mínima entre chamadas
        self.timeout = timeout  # (conexão, leitura) em segundos; leitura alta porque o World Bank já passou de 30 s
        self.dormir = dormir  # injetável para testes rodarem sem esperar
        self._ultima = 0.0  # momento da última chamada
        self.chamadas: list[dict[str, Any]] = []  # registro de auditoria (vai para controle.execucoes)

    def _respeitar_intervalo(self) -> None:
        falta = self.intervalo_min_s - (time.monotonic() - self._ultima)  # quanto falta para a pausa mínima
        if falta > 0:
            self.dormir(falta)  # espera o restante

    def _espera(self, tentativa: int, resposta: Any) -> float:
        if resposta is not None and str(resposta.headers.get("Retry-After", "")).isdigit():
            return float(resposta.headers["Retry-After"])  # a API disse quanto esperar
        return self.espera_base_s * 2 ** (tentativa - 1) + random.uniform(0, 0.5)  # backoff exponencial com jitter

    def _registrar(self, url: str, params: Any, tentativa: int, inicio: float, status: int | None,
                   erro: str | None = None, nbytes: int = 0) -> None:
        self._ultima = time.monotonic()  # marca o fim da chamada
        self.chamadas.append({"url": url, "params": params, "status": status, "tentativa": tentativa,
                              "segundos": round(self._ultima - inicio, 3), "bytes": nbytes, "erro": erro})  # auditoria

    def get_json(self, url: str, params: dict[str, Any] | None = None) -> Any:
        """Faz GET e devolve o JSON; levanta ErroApi se não conseguir."""
        consulta = urlencode(params, quote_via=quote, safe=",") if params else None  # espaço vira %20 e vírgula fica legível
        for tentativa in range(1, self.tentativas + 1):  # 1, 2, ..., tentativas
            self._respeitar_intervalo()  # não martela a API
            inicio = time.monotonic()  # mede a duração
            resposta = None  # sem resposta até o GET voltar
            try:
                resposta = self.sessao.get(url, params=consulta, timeout=self.timeout)  # chamada real
            except (requests.ConnectionError, requests.Timeout) as erro:
                self._registrar(url, params, tentativa, inicio, None, type(erro).__name__)  # falha de rede
                log.warning("%s em %s (tentativa %s)", type(erro).__name__, url, tentativa)
            else:
                nbytes = len(getattr(resposta, "content", b"") or b"")  # tamanho da resposta
                if resposta.status_code == 200:
                    try:
                        dados = resposta.json()  # converte o corpo
                    except ValueError:  # 200 com corpo que não é JSON: já aconteceu e passou ao repetir (OB-17)
                        self._registrar(url, params, tentativa, inicio, 200, "corpo_nao_json", nbytes)
                        log.warning("200 sem JSON em %s (tentativa %s)", url, tentativa)
                    else:
                        self._registrar(url, params, tentativa, inicio, 200, None, nbytes)  # sucesso
                        return dados
                else:
                    self._registrar(url, params, tentativa, inicio, resposta.status_code, None, nbytes)
                    if resposta.status_code not in STATUS_REPETIVEIS:
                        raise ErroApi(f"HTTP {resposta.status_code} não repetível em {url}: {resposta.text[:200]}")  # 4xx
                    log.warning("HTTP %s em %s (tentativa %s)", resposta.status_code, url, tentativa)  # temporário
            if tentativa < self.tentativas:
                self.dormir(self._espera(tentativa, resposta))  # espera antes de tentar de novo
        raise ErroApi(f"Esgotadas {self.tentativas} tentativas em {url}")  # desistiu
