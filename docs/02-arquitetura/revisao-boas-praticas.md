# Revisão de boas práticas do código

> Atualizado em 14/12/2026

Revisão do repositório contra a documentação oficial da Databricks, o PEP 8 (guia de estilo do Python), a modelagem dimensional de Kimball e a arquitetura medalhão. Conferido no código e, para nomes de tabelas e colunas, no `information_schema` de `ft03_final`. Ferramenta: `ruff` (análise estática do Python) em `src/` e `tests/`.

Veredito: o código segue as boas práticas que o nível Pleno pede (modularização, reuso, idempotência, testes, parametrização, governança no Unity Catalog). Nenhum achado bloqueia a entrega. As melhorias da seção 4 são para depois ou para citar na apresentação como próximo passo.

## 1. Modularização e reuso
| Prática | Situação | Evidência | Referência |
|---|---|---|---|
| Lógica fora dos notebooks, em pacote Python testável | Implementado | `src/ft03`: `http_client`, `fontes`, `landing`, `config`, `delta_util` e as regras da Silver como funções puras DataFrame para DataFrame (`silver_eonet`, `silver_power`, `silver_world_bank`) | Databricks: [Work with Python and R modules](https://docs.databricks.com/aws/en/files/workspace-modules) |
| Um ponto único para cada responsabilidade | Implementado | toda chamada HTTP passa por `ClienteHttp`; todo MERGE passa por `delta_util.merge`; todos os endereços e parâmetros fixos em `config.py` | princípio DRY |
| Um notebook genérico parametrizado em vez de cópias | Implementado | `01_ingestao_api` serve as 4 fontes pelo widget `fonte`; `02_bronze` serve as 7 entidades | enunciado, seção 04 (Pleno) |
| Testes automáticos das regras | Parcial | `pytest`: 18 passaram, 3 pulados; os testes da Silver precisam de `pyspark` e são pulados no CI (DT-03) | |
| Import do pacote nos notebooks | Implementado | célula "Importar as regras do repositório" monta o caminho `/Workspace/.../src` e limpa o cache do módulo depois de um Pull (OB-30). A Databricks põe só a raiz da Git folder no `sys.path`; como o pacote está em `src/`, o caminho manual é necessário | Databricks: [Work with Python and R modules](https://docs.databricks.com/aws/en/files/workspace-modules) |

## 2. Engenharia de dados e Delta Lake
| Prática | Situação | Evidência | Referência |
|---|---|---|---|
| Landing imutável e Bronze fiel com metadados | Implementado | JSON gravado como veio, com sha256 em `controle.arquivos`; Bronze em append com `_metadata.file_path`, lote e horário | arquitetura medalhão |
| Bronze idempotente | Implementado | só lê arquivo que a Bronze ainda não tem (comparação pelo nome do arquivo) | |
| Schema explícito onde a fonte varia | Implementado | eventos do EONET, POWER e World Bank com schema declarado (OB-25) | |
| Upsert idempotente com proteção contra lote antigo | Implementado | `MERGE ... WHEN MATCHED AND s._lote_id >= t._lote_id`; histórico mostra reexecução com 0 inseridas | Delta Lake: MERGE |
| Deduplicação determinística | Implementado | `row_number` por chave ordenado por lote e arquivo | |
| Linhas inválidas separadas, não descartadas | Implementado | tabelas `_rejeitadas` com `motivo` | |
| Liquid clustering nas colunas de filtro | Implementado | `CLUSTER BY` em Silver e Gold (`delta_util.criar_tabela`, `04_gold`) | Databricks recomenda liquid clustering para tabelas novas |
| OPTIMIZE e VACUUM com retenção segura | Implementado | `05_manutencao_delta` recusa retenção menor que 168 horas | VACUUM: padrão de 7 dias |
| Gold recalculada inteira a cada execução | Aceito | `CREATE OR REPLACE TABLE ... AS SELECT`: volume pequeno, e o histórico do Delta guarda a versão anterior (Time Travel) | |
| Qualidade como portão do Job | Implementado | `06_validacao` falha o Job se uma regra crítica quebrar; o CD usa isso como portão de QA | |
| Governança no Unity Catalog | Implementado | nomes em 3 níveis; comentário em todas as tabelas e em todas as colunas da Gold | |

## 3. Nomenclatura
Convenção do projeto, aplicada de forma consistente:

| Onde | Convenção | Exemplo | Referência |
|---|---|---|---|
| Funções, variáveis e módulos Python | `snake_case` | `gravar_json`, `silver_eonet` | PEP 8 |
| Classes e exceções | `CapWords` | `ClienteHttp`, `ErroApi` | PEP 8 |
| Constantes | `MAIUSCULAS_COM_SUBLINHADO` | `POWER_DIAS_ANTES`, `CATALOGO` | PEP 8 |
| Catálogo, schemas, tabelas, colunas | minúsculas em `snake_case`, sem acento | `ft03_final.gold.fato_evento` | Unity Catalog guarda nomes em minúsculas |
| Schemas | camadas do medalhão | `landing`, `bronze`, `silver`, `gold`, `controle` | arquitetura medalhão |
| Tabelas da Bronze e da Silver | `<fonte>_<entidade>` | `eonet_eventos`, `wb_indicadores` | |
| Tabelas da Gold | prefixo pelo papel no modelo | `dim_`, `fato_`, `ponte_`, `agg_` | Kimball (dimensão, fato, ponte) |
| Colunas técnicas | prefixo `_` | `_lote_id`, `_ingestao_ts`, `_atualizado_em` | mesmo padrão do `_metadata` da Databricks |
| Medidas | unidade no fim do nome | `precipitacao_mm_dia`, `temperatura_max_c`, `vento_10m_m_s` | |
| Notebooks | número da etapa + assunto | `03_silver_eonet` | ordem de execução visível |

Desvios encontrados (pequenos, não corrigidos para não quebrar painel, Genie e funções que já usam esses nomes):
- Booleanos sem prefixo único: `fato_evento.aberto` e `silver.wb_paises.eh_agregado`.
- Referência de fronteiras com dois prefixos: `bronze.referencia_paises` e `silver.ref_paises_poligonos`.
- Identificadores em português e nomes de camada em inglês (bronze, silver, gold): é o padrão do mercado para as camadas e foi mantido de propósito.
- `ruff` aponta `F` como apelido de `pyspark.sql.functions` (N812) e `ErroApi` sem o sufixo `Error` (N818). O `F` é a convenção da comunidade PySpark; `Erro` já é o sufixo em português.

## 4. Melhorias recomendadas (não bloqueiam a entrega)
Execução e prioridade em `docs/00-gestao/backlog-melhorias.md`: BP-02, BP-03 e BP-05 e a primeira parte do BP-04 entram na onda 1 (14/12/2026); BP-01 e o resto do BP-04 entraram na onda 3 (14/12/2026, MLH-11 e MLH-12); para o BP-06 a proposta é manter o nome atual (D-22).

| ID | Melhoria | Por quê | Referência |
|---|---|---|---|
| BP-01 | Empacotar `src/ft03` como wheel no bundle (`artifacts`) e declarar como dependência do ambiente serverless do Job | tira a célula de `sys.path` dos notebooks e fixa a versão do código em cada deploy | Databricks: [Build a Python wheel file using bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel), [Configure the serverless environment](https://docs.databricks.com/aws/en/compute/serverless/dependencies) |
| BP-02 | Rodar os testes da Silver no CI instalando `pyspark` e `delta-spark` no job `testes` | as regras da Silver passam a ter rede de segurança automática (DT-03) | |
| BP-03 | `ruff` no CI com o padrão do projeto (linha de 120, ignorar N812) | estilo verificado em todo pull request | PEP 8 |
| BP-04 | Nos notebooks Python, montar SQL com `IDENTIFIER()` e marcadores de parâmetro, como o `00_setup.sql` já faz, em vez de f-string | valor de widget nunca vira SQL solto | Databricks: cláusula `IDENTIFIER` |
| BP-05 | Tipos (type hints) e escape de aspas no comentário em `delta_util.py` | um comentário com apóstrofo quebraria o `CREATE TABLE` | PEP 484 |
| BP-06 | Padronizar booleanos como `eh_<coisa>` numa próxima versão da Gold | nome diz que a coluna é sim ou não | |

## 5. Números da análise estática (14/12/2026)
`ruff check src tests --select E,F,W,N,B,UP,SIM --line-length 120`: 0 erros de `F` (nada de import sem uso nem nome indefinido); 67 linhas acima de 120 caracteres (efeito da regra do projeto de comentar cada linha), 8 N812 (`F` do PySpark), 3 E731 (lambda atribuída), 2 E741 (variável `l`), 1 UP035, 1 N818, 1 B905.