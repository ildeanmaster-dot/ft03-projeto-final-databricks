"""Testes da extração sem rede: janelas, paginação, landing, manifesto e watermark."""
import json
from datetime import date

import pytest  # para esperar exceções

from ft03 import extrair
from ft03.controle import watermarks
from ft03.http_client import ErroApi


def test_janelas_cobrem_periodo_sem_sobrepor():
    j = list(extrair.janelas(date(2026, 1, 1), date(2026, 3, 5), 31))
    assert j[0] == (date(2026, 1, 1), date(2026, 1, 31)) and j[-1][1] == date(2026, 3, 5)
    assert all(b[0] == a[1].fromordinal(a[1].toordinal() + 1) for a, b in zip(j, j[1:]))


class CliFalso:
    """Devolve respostas conforme a URL; Focus com 2 páginas (1000 + 3 linhas)."""
    def __init__(self):
        self.chamadas = []
    def get_json(self, url, params=None):
        self.chamadas.append({"tentativa": 1})
        if url.endswith("Moedas"):
            return {"value": [{"simbolo": "USD"}, {"simbolo": "EUR"}]}
        if "CotacaoMoedaPeriodo" in url:
            return {"value": [{"cotacaoCompra": 5.0}]}
        if "Expectativas" in url:
            return {"value": [{}] * (1000 if params["$skip"] == 0 else 3)}
        return [{"data": "01/12/2026", "valor": "10.5"}]


def test_lote_completo_e_watermark(tmp_path):
    m = extrair.executar(date(2026, 11, 1), date(2026, 12, 5), "incremental", raiz=tmp_path, cli=CliFalso())
    assert m["status"] == "sucesso"
    focus = m["entidades"]["expectativas_focus"]["arquivos"]
    assert [f["linhas"] for f in focus] == [1000, 3]
    assert len(m["entidades"]["cotacoes_ptax"]["arquivos"]) == 2 * 2
    caminho = tmp_path / m["entidades"]["moedas"]["arquivos"][0]["caminho"]
    assert "moedas/ano=" in caminho.as_posix() and "/mes=" in caminho.as_posix() and "/dia=" in caminho.as_posix()
    assert json.loads(caminho.read_text(encoding="utf-8"))["value"][0]["simbolo"] == "USD"
    assert watermarks(tmp_path / "_manifestos")["series_sgs"] == date(2026, 12, 5)


def test_ptax_grava_a_moeda_junto_da_resposta(tmp_path):
    """A linha da PTAX não traz a moeda (OB-16): cada arquivo guarda {"moeda", "dados"} (D-10)."""
    m = extrair.executar(date(2026, 12, 1), date(2026, 12, 8), "incremental", raiz=tmp_path, cli=CliFalso())
    arquivos = m["entidades"]["cotacoes_ptax"]["arquivos"]  # 2 moedas x 1 janela
    moedas = set()
    for arq in arquivos:
        conteudo = json.loads((tmp_path / arq["caminho"]).read_text(encoding="utf-8"))
        assert set(conteudo) == {"moeda", "dados"}  # só o envelope novo
        assert f"_{conteudo['moeda']}_j" in arq["caminho"]  # a moeda do conteúdo é a do nome do arquivo
        assert conteudo["dados"]["value"] == [{"cotacaoCompra": 5.0}] and arq["linhas"] == 1  # resposta intacta, linhas contadas em dados.value
        moedas.add(conteudo["moeda"])
    assert moedas == {"USD", "EUR"}


def test_sgs_sem_valor_na_janela_vira_zero_linhas(tmp_path):
    class CliSgsVazio(CliFalso):
        def get_json(self, url, params=None):
            if "bcdata.sgs.433" in url:
                raise ErroApi('HTTP 404 não repetível: {"erro":{"detail":"SGSNegocioException: Value(s) not found"}}')
            return super().get_json(url, params)
    m = extrair.executar(date(2026, 12, 1), date(2026, 12, 8), "incremental", raiz=tmp_path, cli=CliSgsVazio())
    assert m["status"] == "sucesso"
    assert [a["linhas"] for a in m["entidades"]["series_sgs"]["arquivos"]] == [1, 0, 1]  # séries 432, 433, 1


def test_sgs_outro_404_continua_sendo_falha(tmp_path):
    class CliSgs404(CliFalso):
        def get_json(self, url, params=None):
            if "bcdata.sgs.433" in url:
                raise ErroApi("HTTP 404 não repetível: serie inexistente")
            return super().get_json(url, params)
    with pytest.raises(ErroApi):
        extrair.executar(date(2026, 12, 1), date(2026, 12, 8), "incremental", raiz=tmp_path, cli=CliSgs404())


def test_falha_grava_manifesto_sem_avancar_watermark(tmp_path):
    class CliQuebra(CliFalso):
        def get_json(self, url, params=None):
            if "Expectativas" in url:
                raise RuntimeError("API fora")
            return super().get_json(url, params)
    try:
        extrair.executar(date(2026, 11, 1), date(2026, 12, 5), "incremental", raiz=tmp_path, cli=CliQuebra())
    except RuntimeError:
        pass
    manifestos = list((tmp_path / "_manifestos").glob("*.json"))
    assert len(manifestos) == 1 and json.loads(manifestos[0].read_text())["status"] == "falha"
    assert watermarks(tmp_path / "_manifestos") == {}
