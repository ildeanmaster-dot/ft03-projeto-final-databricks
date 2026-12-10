"""O que faz: grava cada resposta da API como arquivo JSON na landing (volume do Unity Catalog).
O que contém: o caminho no padrão entidade/ano=AAAA/mes=MM/dia=DD e o hash do arquivo.
Resultado esperado: o JSON gravado é exatamente o que a API devolveu."""
from __future__ import annotations

import hashlib  # sha256 do arquivo, para auditoria
import json  # serialização sem alterar o conteúdo
from datetime import datetime  # data de extração
from pathlib import Path  # caminhos (funciona em /Volumes no serverless)
from typing import Any  # JSON genérico


def caminho_arquivo(raiz: Path, entidade: str, extraido_em: datetime, sufixo: str) -> Path:
    """Monta <raiz>/<entidade>/ano=AAAA/mes=MM/dia=DD/<entidade>_<AAAAMMDDTHHMMSSZ>_<sufixo>.json."""
    pasta = raiz / entidade / f"ano={extraido_em:%Y}" / f"mes={extraido_em:%m}" / f"dia={extraido_em:%d}"  # partição por data de extração
    return pasta / f"{entidade}_{extraido_em:%Y%m%dT%H%M%SZ}_{sufixo}.json"  # nome único por lote e parte


def gravar_json(raiz: Path, entidade: str, extraido_em: datetime, sufixo: str, conteudo: Any) -> dict[str, Any]:
    """Grava o JSON e devolve o registro do arquivo (vai para controle.arquivos)."""
    caminho = caminho_arquivo(raiz, entidade, extraido_em, sufixo)  # destino
    caminho.parent.mkdir(parents=True, exist_ok=True)  # cria as pastas da partição
    dados = json.dumps(conteudo, ensure_ascii=False).encode("utf-8")  # mesmo conteúdo, em UTF-8
    caminho.write_bytes(dados)  # grava de uma vez
    return {"entidade": entidade, "arquivo": caminho.as_posix(), "bytes": len(dados),
            "sha256": hashlib.sha256(dados).hexdigest()}  # caminho completo, tamanho e hash
