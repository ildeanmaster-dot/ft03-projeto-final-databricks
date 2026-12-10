"""O que faz: grava cada resposta da API como arquivo JSON na landing local.
O que contém: caminho no padrão entidade/ano=AAAA/mes=MM/dia=DD e hash do arquivo.
Resultado esperado: o JSON gravado é exatamente o que a API devolveu."""
from __future__ import annotations

import hashlib  # sha256 para conferir a cópia no Databricks
import json  # serialização sem alterar o conteúdo
from datetime import datetime  # data de extração
from pathlib import Path  # caminhos
from typing import Any  # JSON genérico


def caminho_arquivo(raiz: Path, entidade: str, extraido_em: datetime, sufixo: str) -> Path:
    """Monta landing/<entidade>/ano=AAAA/mes=MM/dia=DD/<entidade>_<AAAAMMDDTHHMMSSZ>_<sufixo>.json."""
    pasta = raiz / entidade / f"ano={extraido_em:%Y}" / f"mes={extraido_em:%m}" / f"dia={extraido_em:%d}"  # partição por data de extração
    return pasta / f"{entidade}_{extraido_em:%Y%m%dT%H%M%SZ}_{sufixo}.json"  # nome único por lote e página


def gravar_json(raiz: Path, entidade: str, extraido_em: datetime, sufixo: str, conteudo: Any) -> dict[str, Any]:
    """Grava o JSON e devolve o registro do arquivo para o manifesto."""
    caminho = caminho_arquivo(raiz, entidade, extraido_em, sufixo)  # destino
    caminho.parent.mkdir(parents=True, exist_ok=True)  # cria as pastas da partição
    dados = json.dumps(conteudo, ensure_ascii=False).encode("utf-8")  # mesmo conteúdo, em UTF-8
    caminho.write_bytes(dados)  # grava de uma vez
    return {"caminho": caminho.relative_to(raiz).as_posix(), "bytes": len(dados),
            "sha256": hashlib.sha256(dados).hexdigest()}  # caminho relativo à landing, tamanho e hash
