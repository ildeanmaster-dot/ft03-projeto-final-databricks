# Portal de gestão do projeto

`index.html` é o painel de gestão do projeto em **um único arquivo** que abre offline (Chrome ou Edge). É **gerado** a partir dos documentos: não editar à mão.

## O que tem
| Seção | De onde vem |
|---|---|
| Painel | veredito dos requisitos obrigatórios, entregáveis, dias até a entrega, débitos, requisitos com evidência, etapas, cronograma, próximos passos, pendências e links |
| Progresso | `docs/00-gestao/estado-do-projeto.md` e `CHANGELOG.md` |
| Cronograma, Checklist de entrega, Plano | documentos de `docs/00-gestao` |
| Requisitos e evidências | `docs/01-negocio/requisitos.md` (filtros por tipo, status e prioridade) |
| Decisões e pendências | `docs/00-gestao/decisoes-e-pendencias.md` (seção 1 decisões, seção 2 pendências abertas) |
| Arquitetura e modelo | blocos `mermaid` de `docs/02-arquitetura/arquitetura.md` e `modelo-gold.md`, um por aba |
| Boas práticas, Job, CI/CD, Painel AI/BI, README, Roteiro | documentos correspondentes |
| Débito técnico, Riscos, Observações, Histórico | documentos correspondentes |
| Todos os documentos | todos os `.md` de `docs/`, o README e o CHANGELOG, com busca |

## Como regerar
```
python portal/gerar_portal.py
```
Saída esperada: `portal/index.html: N KB · 49 documentos · 0 regras · 24 requisitos · 9 débitos · 0 fluxos · 4 diagramas · 0 fluxogramas`. Rodar depois de mudar qualquer documento.

As imagens dos documentos (ex.: `evidencias/`) são lidas da pasta do projeto: abrir o `index.html` dentro do repositório.

## Arquivos
| Arquivo | Papel |
|---|---|
| `gerar_portal.py` | Gerador (só biblioteca padrão do Python) |
| `modelo/portal.html`, `portal.css`, `portal.js` | Modelo da página, adaptado do portal do projeto Sismos x Clima (painel com requisitos x evidência, entregáveis e prazo) |
| `dados/portal.json` | Nome, cores, menu, caminhos dos documentos e prazo da entrega |
| `dados/licenciamento.json` | Vazio: o projeto não usa licença paga (a seção está fora do menu) |
| `vendor/` | `mermaid.min.js` 11.12.0 e `marked.min.js` 15.0.12 (licença MIT) |

Regra: nada é inventado no portal; o que não está nos documentos ou no código não aparece.
