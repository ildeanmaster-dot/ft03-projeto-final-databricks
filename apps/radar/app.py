"""Radar de eventos naturais: Databricks App (Streamlit) do projeto FT03.

Lê a Gold pelas funções do notebook 09 (as mesmas que o MCP expõe aos agentes) e conversa com o Genie Agent.
Credenciais: o próprio app injeta as do service principal (Config() lê do ambiente); nada de token no código.
"""
import os

import pandas as pd
import streamlit as st
from databricks import sql
from databricks.sdk import WorkspaceClient
from databricks.sdk.core import Config

# O app de dev lê o catálogo de dev; o de prod, o catálogo de prod (o nome do app vem do runtime do Databricks Apps)
CATALOGO = os.getenv("FT03_CATALOGO") or ("ft03_dev" if os.getenv("DATABRICKS_APP_NAME", "").endswith("-dev") else "ft03_final")
GENIE_ID = os.getenv("FT03_GENIE_AGENT_ID", "")
WAREHOUSE_ID = os.getenv("DATABRICKS_WAREHOUSE_ID", "")
G = f"{CATALOGO}.gold"

st.set_page_config(page_title="Radar de eventos naturais", page_icon="🌋", layout="wide")
cfg = Config()


@st.cache_resource
def conexao():
    """Uma conexão por processo com o SQL warehouse do recurso do app."""
    return sql.connect(server_hostname=cfg.host, http_path=f"/sql/1.0/warehouses/{WAREHOUSE_ID}",
                       credentials_provider=lambda: cfg.authenticate)


@st.cache_data(ttl=600)
def _consulta(texto: str, parametros: tuple = ()) -> pd.DataFrame:
    """Consulta com parâmetros nomeados (:nome) e cache de 10 minutos."""
    with conexao().cursor() as cur:
        cur.execute(texto, dict(parametros))
        return cur.fetchall_arrow().to_pandas()


def consulta(texto: str, parametros: tuple = ()) -> pd.DataFrame:
    """Mostra o erro na aba em vez de derrubar a página inteira (ex.: falta de GRANT ao service principal do app)."""
    try:
        return _consulta(texto, parametros)
    except Exception as erro:
        msg = str(erro)
        if "TABLE_OR_VIEW_NOT_FOUND" in msg or "ROUTINE_NOT_FOUND" in msg or "PERMISSION_DENIED" in msg:
            st.error(f"O app não enxerga `{G}`. Confira se a Gold existe nesse catálogo e se o service principal do app tem "
                     "USE CATALOG, USE SCHEMA, SELECT e EXECUTE (docs/05-operacao/integracoes.md).")
        else:
            st.error(f"Consulta falhou: {msg[:300]}")
        return None


SEM_PAIS = "Sem país (mar ou gelo)"  # evento fora de qualquer polígono de país (ADR-012), como icebergs


def tabela(df: pd.DataFrame) -> None:
    """Mostra a tabela sem 'None' no país e com o ano sem separador de milhar (2026, não 2,026)."""
    df = df.copy()
    if "pais" in df.columns:
        df["pais"] = df["pais"].fillna(SEM_PAIS)
    formato = {c: st.column_config.NumberColumn(format="%d") for c in ("ano", "duracao_dias") if c in df.columns}
    st.dataframe(df, hide_index=True, width="stretch", column_config=formato)


st.title("Radar de eventos naturais")
st.caption(f"NASA EONET + NASA POWER + World Bank · catálogo `{CATALOGO}` · dados da camada Gold")

aba_resumo, aba_pais, aba_abertos, aba_clima, aba_genie = st.tabs(
    ["Resumo", "Por país", "Eventos abertos", "Clima do evento", "Pergunte ao Genie"])

with aba_resumo:
    k = consulta(f"SELECT count(*) AS eventos, count_if(aberto) AS abertos, count(DISTINCT pais_ne_id) AS paises FROM {G}.fato_evento")
    if k is not None:
        c1, c2, c3 = st.columns(3)
        c1.metric("Eventos", f"{int(k.eventos[0]):,}".replace(",", "."))
        c2.metric("Ainda abertos", f"{int(k.abertos[0]):,}".replace(",", "."))
        c3.metric("Países com evento", int(k.paises[0]))
        cat = consulta(f"""SELECT c.titulo AS categoria, count(*) AS eventos FROM {G}.fato_evento e
                           JOIN {G}.dim_categoria c USING (categoria_id) GROUP BY ALL ORDER BY eventos DESC""")
        if cat is not None:
            st.bar_chart(cat, x="categoria", y="eventos", horizontal=True)

with aba_pais:
    pais = st.text_input("País (parte do nome, em português ou inglês)", "Brasil")
    ano = st.number_input("Ano (0 = todos)", min_value=0, max_value=2100, value=0, step=1)
    if pais:
        df = consulta(f"SELECT * FROM {G}.fn_eventos_pais(:pais, :ano)",
                      (("pais", pais), ("ano", int(ano) or None)))
        if df is not None:
            tabela(df)

with aba_abertos:
    categoria = st.selectbox("Categoria", ["(todas)", "Wildfires", "Severe Storms", "Volcanoes", "Floods", "Sea and Lake Ice"])
    limite = st.slider("Quantos eventos", 5, 100, 20)
    df = consulta(f"SELECT * FROM {G}.fn_eventos_abertos(:categoria, :limite)",
                  (("categoria", None if categoria == "(todas)" else categoria), ("limite", limite)))
    if df is not None:
        tabela(df)

with aba_clima:
    evento = st.text_input("Id do evento (ex.: EONET_10086)", "EONET_10086")
    if evento:
        df = consulta(f"SELECT * FROM {G}.fn_clima_evento(:evento)", (("evento", evento.strip()),))
        if df is None:
            pass
        elif df.empty:
            st.info("Evento sem clima carregado (só a amostra do NASA POWER tem clima).")
        else:
            tabela(df)

with aba_genie:
    st.write("Pergunte em português. O Genie Agent do painel escreve e roda o SQL na Gold de prod.")
    pergunta = st.chat_input("Ex.: quais os 5 países com mais incêndios em 2026?")
    if pergunta and not GENIE_ID:
        st.info("O Genie não está ligado neste app (falta o id do Genie Agent na configuração).")
    elif pergunta:
        st.chat_message("user").write(pergunta)
        w = WorkspaceClient()
        try:
            with st.spinner("O Genie está pensando..."):
                msg = w.genie.start_conversation_and_wait(GENIE_ID, pergunta)
        except Exception as erro:  # detalhe técnico só no log do app, não na tela
            print(f"Genie falhou: {erro}")
            st.warning("O Genie não conseguiu responder agora. Tente de novo em instantes ou reformule a pergunta.")
            st.stop()
        with st.chat_message("assistant"):
            for anexo in msg.attachments or []:
                if anexo.text and anexo.text.content:
                    st.write(anexo.text.content)
                if anexo.query:
                    st.caption(anexo.query.description or "Consulta gerada")
                    st.code(anexo.query.query, language="sql")
                    try:
                        r = w.genie.get_message_attachment_query_result(GENIE_ID, msg.conversation_id, msg.message_id, anexo.attachment_id)
                        dados = r.statement_response
                        colunas = [c.name for c in dados.manifest.schema.columns]
                        st.dataframe(pd.DataFrame(dados.result.data_array or [], columns=colunas), hide_index=True)
                    except Exception as erro:  # o texto e o SQL já foram mostrados; o detalhe vai para o log do app
                        print(f"Resultado do Genie não carregado: {erro}")
                        st.caption("A tabela do resultado não carregou. O SQL acima mostra o que o Genie consultou.")
