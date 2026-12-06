-- 1. Etanol compensa? Paridade por estado no último mês (regra: abaixo de 70%)
WITH ultimo AS (SELECT MAX(mes) AS mes FROM precos)
SELECT uf,
       ROUND(AVG(preco) FILTER (WHERE produto = 'Gasolina'), 2) AS gasolina,
       ROUND(AVG(preco) FILTER (WHERE produto = 'Etanol'), 2)   AS etanol,
       ROUND(100 * AVG(preco) FILTER (WHERE produto = 'Etanol')
                 / AVG(preco) FILTER (WHERE produto = 'Gasolina'), 1) AS paridade_pct,
       CASE WHEN AVG(preco) FILTER (WHERE produto = 'Etanol')
                 / AVG(preco) FILTER (WHERE produto = 'Gasolina') < 0.70
            THEN 'Etanol' ELSE 'Gasolina' END AS compensa
FROM precos
WHERE mes = (SELECT mes FROM ultimo)
GROUP BY uf
ORDER BY paridade_pct;

-- 2. Evolução mês a mês no seu estado, com variação (LAG)
SELECT mes,
       ROUND(AVG(gasolina), 2) AS gasolina,
       ROUND(AVG(etanol), 2)   AS etanol,
       ROUND(100 * (AVG(gasolina) / LAG(AVG(gasolina)) OVER (ORDER BY mes) - 1), 1)
         AS var_gasolina_pct,
       ROUND(100 * AVG(etanol) / AVG(gasolina), 1) AS paridade_pct
FROM cidade_mes
WHERE uf = 'SP'                     -- troque pela sua UF
GROUP BY mes ORDER BY mes;

-- 3. Quantos meses o etanol compensou em cada cidade do seu estado?
SELECT municipio,
       COUNT(*)                                     AS meses,
       COUNT(*) FILTER (WHERE etanol / gasolina < 0.70) AS meses_etanol_compensa,
       ROUND(100 * AVG(etanol / gasolina), 1)       AS paridade_media_pct
FROM cidade_mes
WHERE uf = 'SP' AND etanol IS NOT NULL AND gasolina IS NOT NULL
GROUP BY municipio
ORDER BY paridade_media_pct;

-- 4. Postos bandeira branca são mais baratos? (gasolina, últimos 6 meses)
SELECT CASE WHEN bandeira = 'BRANCA' THEN 'Bandeira branca' ELSE bandeira END AS bandeira,
       COUNT(DISTINCT cnpj)  AS postos,
       ROUND(AVG(preco), 3)  AS preco_medio,
       ROUND(AVG(preco) - AVG(AVG(preco)) OVER (), 3) AS dif_da_media
FROM precos
WHERE produto = 'Gasolina'
  AND mes >= (SELECT MAX(mes) FROM precos) - INTERVAL 5 MONTH
GROUP BY ALL
HAVING COUNT(DISTINCT cnpj) >= 30
ORDER BY preco_medio;

-- 5. Diferença entre o posto mais caro e o mais barato na mesma cidade (último mês)
SELECT uf, municipio,
       COUNT(DISTINCT cnpj)             AS postos,
       MIN(preco)                       AS mais_barato,
       MAX(preco)                       AS mais_caro,
       ROUND(MAX(preco) - MIN(preco), 2) AS diferenca_por_litro,
       ROUND(50 * (MAX(preco) - MIN(preco)), 2) AS economia_tanque_50l
FROM precos
WHERE produto = 'Gasolina' AND mes = (SELECT MAX(mes) FROM precos)
GROUP BY uf, municipio
HAVING COUNT(DISTINCT cnpj) >= 10
ORDER BY diferenca_por_litro DESC
LIMIT 10;

-- 6. Os 3 bairros com gasolina mais barata na sua cidade (ROW_NUMBER + QUALIFY)
SELECT bairro, ROUND(AVG(preco), 3) AS preco_medio, COUNT(DISTINCT cnpj) AS postos,
       ROW_NUMBER() OVER (ORDER BY AVG(preco)) AS posicao
FROM precos
WHERE produto = 'Gasolina'
  AND strip_accents(municipio) = 'SAO PAULO'   -- troque pela sua cidade
  AND mes >= (SELECT MAX(mes) FROM precos) - INTERVAL 2 MONTH
GROUP BY bairro
HAVING COUNT(DISTINCT cnpj) >= 3
QUALIFY posicao <= 3;
-- 7. Diferença "justa" em São Paulo: 10% mais baratos x 10% mais caros
SELECT ROUND(quantile_cont(preco, 0.10), 2) AS p10_barato,
       ROUND(quantile_cont(preco, 0.90), 2) AS p90_caro,
       ROUND(50 * (quantile_cont(preco, 0.90) - quantile_cont(preco, 0.10)), 2)
         AS economia_tanque_50l
FROM precos
WHERE produto = 'Gasolina' AND strip_accents(municipio) = 'SAO PAULO'
  AND mes = (SELECT MAX(mes) FROM precos);