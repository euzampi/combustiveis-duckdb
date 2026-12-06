-- 1. Quantas linhas, postos e semanas de pesquisa temos?
SELECT COUNT(*)                      AS coletas,
       COUNT(DISTINCT cnpj)          AS postos,
       COUNT(DISTINCT municipio)     AS municipios,
       MIN(data_coleta)              AS primeira_coleta,
       MAX(data_coleta)              AS ultima_coleta
FROM 'dados/precos.parquet';

-- 2. Raio-X das colunas: mínimo, máximo, nulos
SUMMARIZE SELECT uf, municipio, produto, data_coleta, valor_venda, bandeira
FROM 'dados/precos.parquet';

-- 3. Quais produtos existem e quantas coletas de cada?
SELECT produto, COUNT(*) AS coletas, ROUND(AVG(valor_venda), 2) AS preco_medio
FROM 'dados/precos.parquet'
GROUP BY produto ORDER BY coletas DESC;

-- 4. Problemas de qualidade
SELECT COUNT(*) FILTER (WHERE valor_venda IS NULL)               AS sem_preco,
       COUNT(*) FILTER (WHERE valor_venda < 1 OR valor_venda > 15) AS preco_estranho,
       COUNT(*) FILTER (WHERE data_coleta IS NULL)               AS sem_data
FROM 'dados/precos.parquet';