"""Testes do cliente HTTP: sucesso, 429 com Retry-After, 5xx, timeout, 4xx e esgotamento."""
import requests  # exceções reais
import pytest  # framework de teste

from ft03.http_client import ClienteHttp, ErroApi


class Resp:
    def __init__(self, status, corpo=None, headers=None):
        self.status_code, self._corpo, self.headers, self.text = status, corpo, headers or {}, str(corpo)
    def json(self):
        return self._corpo


class Sessao:
    """Sessão falsa que devolve as respostas na ordem."""
    def __init__(self, respostas):
        self.respostas, self.n, self.ultimo_params = list(respostas), 0, None
    def get(self, url, params=None, timeout=None):
        self.n += 1
        self.ultimo_params = params  # guarda a consulta enviada, para o teste do %20
        r = self.respostas.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def cliente(respostas, esperas):
    return ClienteHttp(Sessao(respostas), tentativas=3, intervalo_min_s=0, dormir=esperas.append)


def test_sucesso_direto():
    e = []
    assert cliente([Resp(200, {"value": [1]})], e).get_json("u") == {"value": [1]}
    assert e == []


def test_429_respeita_retry_after():
    e = []
    assert cliente([Resp(429, headers={"Retry-After": "7"}), Resp(200, [])], e).get_json("u") == []
    assert e == [7.0]


def test_503_e_timeout_repetem():
    e = []
    c = cliente([Resp(503), requests.Timeout(), Resp(200, {"ok": 1})], e)
    assert c.get_json("u") == {"ok": 1}
    assert len(e) == 2 and [x["tentativa"] for x in c.chamadas] == [1, 2, 3]


def test_400_falha_sem_repetir():
    c = cliente([Resp(400, "parametro invalido")], [])
    with pytest.raises(ErroApi, match="400"):
        c.get_json("u")
    assert c.sessao.n == 1


def test_espaco_vai_como_20_e_nao_como_mais():
    """A Olinda devolve 400 'The URI is malformed' quando o espaço do $filter vai como '+'."""
    c = cliente([Resp(200, [])], [])
    c.get_json("u", {"$filter": "Indicador eq 'IPCA'", "$top": 2})
    assert c.sessao.ultimo_params == "%24filter=Indicador%20eq%20%27IPCA%27&%24top=2"


def test_esgota_tentativas():
    with pytest.raises(ErroApi, match="Esgotadas"):
        cliente([Resp(500), Resp(502), Resp(504)], []).get_json("u")
