# Exporta os resultados para um Excel com uma aba por análise
import duckdb, pandas as pd

MINHA_UF = "SP"
con = duckdb.connect("combustiveis.duckdb")
consultas = {
    "estados": """SELECT uf, mes, AVG(gasolina) AS gasolina, AVG(etanol) AS etanol,
                         AVG(etanol) / AVG(gasolina) AS paridade
                  FROM cidade_mes GROUP BY ALL ORDER BY uf, mes""",
    "cidades_uf": f"""SELECT municipio, mes, gasolina, etanol,
                             etanol / gasolina AS paridade, postos
                      FROM cidade_mes WHERE uf = '{MINHA_UF}' ORDER BY municipio, mes""",
    "bandeiras": """SELECT CASE WHEN bandeira = 'BRANCA' THEN 'Bandeira branca'
                                ELSE bandeira END AS bandeira,
                           mes, COUNT(DISTINCT cnpj) AS postos, AVG(preco) AS gasolina
                    FROM precos WHERE produto = 'Gasolina' GROUP BY ALL""",
    "brasil_mes": """SELECT mes, produto, AVG(preco) AS preco, COUNT(*) AS coletas
                     FROM precos GROUP BY ALL ORDER BY mes, produto""",
}
with pd.ExcelWriter("saida/combustiveis_resumo.xlsx") as xl:
    for aba, sql in consultas.items():
        df = con.sql(sql).df()
        df.to_excel(xl, sheet_name=aba, index=False)
        print(f"{aba}: {len(df)} linhas")
print("Pronto: saida/combustiveis_resumo.xlsx")