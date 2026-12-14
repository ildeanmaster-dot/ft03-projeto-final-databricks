"""Testes das regras de recorte, da grade do POWER e da paginação do World Bank."""
from datetime import date  # datas das janelas

import pytest  # framework de teste

from ft03 import fontes
from ft03.http_client import ErroApi


class CliFalso:
    """Cliente falso: devolve as respostas na ordem e guarda o que foi pedido."""
    def __init__(self, respostas):
        self.respostas, self.pedidos = list(respostas), []
    def get_json(self, url, params=None):
        self.pedidos.append((url, params))
        return self.respostas.pop(0)


def test_janelas_cobrem_tudo_sem_sobrepor():
    j = fontes.janelas(date(2025, 1, 1), date(2025, 3, 5), 31)
    assert j[0] == (date(2025, 1, 1), date(2025, 1, 31))
    assert j[-1][1] == date(2025, 3, 5)
    assert all((b[0] - a[1]).days == 1 for a, b in zip(j, j[1:], strict=False))  # próxima janela começa no dia seguinte


def test_janela_vazia_quando_inicio_depois_do_fim():
    assert fontes.janelas(date(2025, 2, 1), date(2025, 1, 1), 31) == []


@pytest.mark.parametrize("valor,esperado", [(-5.37, -5.5), (-49.12, -49.0), (0.25, 0.5), (-0.25, 0.0), (10.0, 10.0)])
def test_ponto_grade_meio_grau(valor, esperado):
    assert fontes.ponto_grade(valor, 0.5) == esperado


def test_eonet_eventos_pede_status_all():
    cli = CliFalso([{"events": []}])
    fontes.eonet_eventos(cli, date(2026, 11, 1), date(2026, 11, 7))
    assert cli.pedidos[0][1] == {"status": "all", "start": "2026-11-01", "end": "2026-11-07"}


def test_world_bank_pagina_e_confere_total():
    def cab(p):  # cabeçalho em texto, como veio no 00e
        return {"page": p, "pages": "2", "per_page": "2", "total": "3"}

    cli = CliFalso([[cab(1), [{"id": "A"}, {"id": "B"}]], [cab(2), [{"id": "C"}]]])
    paginas = list(fontes.wb_paises(cli))
    assert len(paginas) == 2 and [params["page"] for _, params in cli.pedidos] == [1, 2]


def test_world_bank_total_divergente_falha():
    cli = CliFalso([[{"page": 1, "pages": 1, "per_page": 50, "total": 5}, [{"id": "A"}]]])
    with pytest.raises(ErroApi, match="cabeçalho diz 5"):
        list(fontes.wb_paises(cli))


def test_world_bank_resposta_de_erro_falha():
    cli = CliFalso([[{"message": [{"id": "120", "key": "Invalid value"}]}]])
    with pytest.raises(ErroApi, match="inesperada"):
        list(fontes.wb_indicador(cli, "XX", 2020, 2021))
