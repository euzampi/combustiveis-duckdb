# ⛽ Etanol ou gasolina? Os preços dos postos no Brasil

Análise de **1,4 milhão de preços de combustíveis** coletados pela ANP em postos de todo o Brasil (jan/2025 a out/2026), feita com **Python**, **SQL (DuckDB)** e **Excel**.

A pergunta: o etanol compensa? A regra prática diz que sim quando ele custa **menos de 70% do preço da gasolina**. Mas isso muda de estado para estado, de cidade para cidade e de mês para mês.

![Painel interativo no Excel](imagens/painel_etanol.gif)

## 🎯 Principais resultados

| Achado | Resultado |
|---|---|
| Estados onde o etanol compensa (out/26) | **9 de 27** (MT, SP, MS, GO, PR, AM, MG, DF, BA) |
| Paridade no Brasil (out/26) | **66,9%** (gasolina R$ 6,54 · etanol R$ 4,37) |
| Cidade de São Paulo | etanol compensou em **18 de 22 meses** |
| Cubatão (SP) | só **10 de 22 meses** |
| São José do Rio Preto (SP) | **22 de 22 meses** |
| Diferença entre postos em São Paulo (p10 x p90) | **R$ 1,00/litro**, ou seja, R$ 50 num tanque de 50 litros |
| Bandeira branca x média | 3 centavos mais barata |

**Conclusão:** a regra dos 70% funciona, mas a resposta depende muito de onde você abastece. Dentro do mesmo estado há cidades em que o etanol venceu em todos os meses e outras em que ele perdeu quase metade das vezes. E dentro da mesma cidade, escolher o posto vale até R$ 50 por tanque.

## 🛠️ O que eu fiz em cada ferramenta

| Etapa | Ferramenta | O que foi feito |
|---|---|---|
| 1. Preparação | **Python** (pandas) | Junta 10 arquivos da ANP (CSV e ZIP), padroniza cabeçalhos que mudam entre os anos, trata encoding (utf-8/latin-1), decimal com vírgula e datas, remove duplicados e salva **1.428.019 linhas** em Parquet |
| 2. Modelagem | **SQL** (DuckDB) | Lê o Parquet direto, filtra gasolina e etanol, cria a tabela `cidade_mes` com os dois preços lado a lado (`FILTER`) |
| 3. Análises | **SQL** (DuckDB) | Paridade por UF, evolução com `LAG`, meses em que o etanol compensou por cidade, bandeiras, diferença entre postos, top 3 bairros com `ROW_NUMBER` + `QUALIFY`, percentis com `quantile_cont` |
| 4. Painel | **Excel** | Cards e gráficos que mudam conforme a cidade escolhida (validação de dados + `AVERAGEIFS`/`COUNTIFS`), barras com cor condicional pela regra dos 70% |

| Python | SQL |
|---|---|
| ![Python](imagens/python.png) | ![SQL](imagens/sql.png) |

## 📁 Estrutura

```
preparar.py            # 1. junta e padroniza os arquivos da ANP -> dados/precos.parquet
rodar.py               # executa um arquivo .sql no DuckDB e mostra os resultados
sql/01_explorar.sql    # contagens, SUMMARIZE, checagens de qualidade
sql/02_modelo.sql      # tabelas precos e cidade_mes
sql/03_analises.sql    # as 7 análises
exportar_excel.py      # exporta os resultados para saida/combustiveis_resumo.xlsx
montar_painel.py       # monta o painel interativo do Excel
excel/                 # cópia do resumo e do painel pronto, para abrir sem rodar nada
imagens/               # prints e GIF do painel
```

## ▶️ Como rodar

1. Baixe os arquivos de gasolina e etanol na página **Série Histórica de Preços de Combustíveis** da ANP (dados.gov.br / gov.br/anp) e coloque em `dados/brutos/`.
2. Instale as dependências: `pip install -r requirements.txt`
3. Rode em ordem:

```bash
python preparar.py
python rodar.py sql/01_explorar.sql
python rodar.py sql/02_modelo.sql
python rodar.py sql/03_analises.sql
python exportar_excel.py
python montar_painel.py
```

4. Abra `saida/painel_combustiveis.xlsx` e escolha a cidade na célula amarela.

> Os dados brutos não estão no repositório por causa do tamanho (cerca de 70 MB). Baixe os arquivos originais da ANP como no passo 1.

## 📚 Fonte

ANP, Agência Nacional do Petróleo, Gás Natural e Biocombustíveis: Série Histórica de Preços de Combustíveis (dados abertos).
