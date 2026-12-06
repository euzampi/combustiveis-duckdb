-- 1. Tabela limpa, só gasolina comum e etanol, com mês e semana
CREATE OR REPLACE TABLE precos AS
SELECT uf, municipio, bairro, cnpj, revenda, bandeira,
       CASE produto WHEN 'GASOLINA' THEN 'Gasolina' ELSE 'Etanol' END AS produto,
       data_coleta,
       date_trunc('month', data_coleta) AS mes,
       valor_venda AS preco
FROM 'dados/precos.parquet'
WHERE produto IN ('GASOLINA', 'ETANOL')
  AND valor_venda BETWEEN 1 AND 15
  AND data_coleta IS NOT NULL;

-- 2. Preço médio por cidade e mês, com gasolina e etanol lado a lado
CREATE OR REPLACE TABLE cidade_mes AS
SELECT uf, municipio, mes,
       AVG(preco) FILTER (WHERE produto = 'Gasolina') AS gasolina,
       AVG(preco) FILTER (WHERE produto = 'Etanol')   AS etanol,
       COUNT(DISTINCT cnpj)                           AS postos
FROM precos
GROUP BY ALL;

-- 3. Conferência
SELECT produto, COUNT(*) AS coletas, MIN(mes) AS de, MAX(mes) AS ate
FROM precos GROUP BY produto;