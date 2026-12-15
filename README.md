# TRIBUTÁRIO SUL — mapeamento de teses PJ e prognóstico para a região Sul

Análise da carteira de processos do escritório: clientes PJ e entidades, sem pessoas físicas, municípios e associações de municípios. Os processos estão agrupados por tese. O material inclui:

- um panorama nacional;
- o estado de origem estimado de cada cliente (corrige o efeito de ajuizar tudo no TRF1/Brasília);
- o prognóstico para novas operações no Sul;
- as oportunidades em ações coletivas transitadas e em teses administrativas;
- a venda cruzada para toda a carteira.

> **Ressalva:** a base de processos não traz o regime tributário dos clientes (lucro real, presumido ou Simples), e é ele que define se cada tese se aplica. Os segmentos e as oportunidades são indicações: confirme o regime e o enquadramento de cada empresa antes da abordagem.

## Ver o painel

A pasta `docs/` tem uma versão autônoma do painel (`docs/index.html`), que pode ser publicada pelo GitHub Pages: Settings → Pages → Branch `main`, pasta `/docs`. Para atualizar a página depois de mudar os dados do painel, rode `python3 scripts/build_pages.py .` na raiz do repositório.

## Pastas

| Pasta | Conteúdo |
|---|---|
| `planilhas/` | Entregáveis em Excel: processos por tese (uma aba por tese), revisão de clientes PF, oportunidades no Sul, venda cruzada e teses para novos clientes |
| `entradas/` | Entradas pequenas: relação de ações coletivas transitadas e revisão manual dos clientes PF |
| `docs/` | Versão do painel para o GitHub Pages |
| `painel/` | Página do painel (`index.html`) e os dados que ela lê (`dados/*.json`) |
| `scripts/` | Código Python da análise, na ordem de execução abaixo |

A exportação original do sistema (`Processos (exportar para excel) (483).xls`, 52 MB, e o PDF de 96 MB) **não está no repositório**, porque passa do limite de upload do GitHub. Para rodar os scripts de novo, eles esperam a estrutura de pastas usada na análise (`in/` para a exportação, `out/` para as planilhas e `dash/` para os dados do painel). Ajuste os caminhos se for usar outra estrutura.

## Ordem dos scripts

1. `cls.py`: classifica os clientes em PF, PJ/entidade, município ou associação de municípios, pelo nome.
2. `build.py`: aplica a revisão manual dos PFs e gera `Processos PJ por tese.xlsx`.
3. `rev.py`: gera a planilha de revisão dos clientes classificados como PF.
4. `an2.py`: monta as categorias de tese, os segmentos de cliente e as regiões.
5. `origem.py`: estima o estado de origem do cliente. Usa, nesta ordem: estado no nome do cliente, autoridade contrária, outros processos do cliente e cidade no nome (lista de municípios do IBGE).
6. `an5.py`: famílias de tese, métricas nacionais e do Sul, e regra de prioridade.
7. `op.py`, `opx.py`, `opd.py`: oportunidades no Sul (coletivas e administrativas).
8. `cross.py`, `cross2.py`, `crossd.py`: venda cruzada nacional e teses para novos clientes.
9. `aplica.py`: a quem cada tese se aplica.

Bibliotecas: `pandas`, `openpyxl`, `xlrd` (para ler o .xls).

## Regra de prioridade (resumo)

| Prioridade | Critério |
|---|---|
| 0 | Habilitação de crédito: etapa depois do êxito, não é tese de venda |
| 1 · Levar já ao Sul | Federal, com 7 ou mais processos em 2025–26 e presença em 8 ou mais estados |
| 2 · Testar no Sul | Demais federais com tração |
| 3 · Validar legislação local | ICMS e ISS |
| 4 · Em queda | 20 ou mais processos desde 2022, mas menos de 10% disso em 2025–26 |
| 5 · Não priorizar | Sem ajuizamentos recentes |

A regra mede a tração do escritório, não o mérito jurídico.

**Atenção:** as planilhas e os dados contêm nomes de clientes e processos. Mantenha este repositório privado.
