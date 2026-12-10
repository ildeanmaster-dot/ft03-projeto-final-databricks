"""O que faz: grava o manifesto de cada lote e calcula a watermark por entidade.
O que contém: o manifesto lista arquivos, hash, linhas e a última data carregada.
Resultado esperado: a próxima extração começa onde a anterior parou, sem consultar o Databricks."""
from __future__ import annotations

import json  # leitura e escrita dos manifestos
from datetime import date  # datas da watermark
from pathlib import Path  # caminhos
from typing import Any  # JSON genérico


def gravar_manifesto(pasta: Path, manifesto: dict[str, Any]) -> Path:
    """Grava _manifestos/<lote_id>.json com recuo legível."""
    pasta.mkdir(parents=True, exist_ok=True)  # cria a pasta se faltar
    caminho = pasta / f"{manifesto['lote_id']}.json"  # um arquivo por lote
    caminho.write_text(json.dumps(manifesto, ensure_ascii=False, indent=2), encoding="utf-8")  # grava
    return caminho


def watermarks(pasta: Path) -> dict[str, date]:
    """Maior data_fim carregada com sucesso por entidade, lida de todos os manifestos."""
    resultado: dict[str, date] = {}  # entidade -> data
    for arquivo in sorted(pasta.glob("*.json")):  # todos os lotes
        m = json.loads(arquivo.read_text(encoding="utf-8"))  # lê o manifesto
        if m.get("status") != "sucesso":
            continue  # lote com falha não avança a watermark
        for entidade, info in m.get("entidades", {}).items():  # cada entidade do lote
            fim = date.fromisoformat(info["data_fim"])  # última data pedida
            if entidade not in resultado or fim > resultado[entidade]:
                resultado[entidade] = fim  # guarda a maior
    return resultado
