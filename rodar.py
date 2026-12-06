# Roda um arquivo .sql no banco combustiveis.duckdb e mostra o resultado de cada consulta
# Uso: python rodar.py sql/01_explorar.sql
import sys, time, duckdb
sys.stdout.reconfigure(encoding="utf-8")  # acentos e bordas da tabela no Windows

con = duckdb.connect("combustiveis.duckdb")
texto = open(sys.argv[1], encoding="utf-8").read()
comandos = [c.strip() for c in texto.split(";") if c.strip() and not all(
    l.strip().startswith("--") or not l.strip() for l in c.splitlines())]

for cmd in comandos:
    linhas = cmd.splitlines()
    titulo = next((l for l in linhas if l.strip().startswith("--")), linhas[0])
    print("\n" + "=" * 70 + "\n" + titulo.strip("- ").strip())
    t = time.perf_counter()
    rel = con.sql(cmd)
    if rel is not None:
        rel.show(max_rows=40, max_width=200)
    print(f"({time.perf_counter() - t:.2f} s)")