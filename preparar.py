# Junta os arquivos da ANP (zip ou csv) em um único Parquet padronizado
import glob, io, os, unicodedata, zipfile
import duckdb, pandas as pd

def limpa(nome):  # "Estado - Sigla" -> "estado sigla"
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    return " ".join(s.replace("-", " ").split())

def padroniza(col):  # nomes mudam entre anos; aqui viram sempre os mesmos
    c = limpa(col)
    if "cnpj" in c: return "cnpj"
    if "estado" in c: return "uf"
    if "regiao" in c: return "regiao"
    if "municip" in c: return "municipio"
    if c == "revenda": return "revenda"
    if "bairro" in c: return "bairro"
    if "produto" in c: return "produto"
    if "data" in c: return "data_coleta"
    if "venda" in c: return "valor_venda"
    if "bandeira" in c: return "bandeira"
    return None

def le_csv(conteudo):
    for enc in ("utf-8", "latin-1"):
        try:
            return pd.read_csv(io.BytesIO(conteudo), sep=";", dtype=str, encoding=enc)
        except UnicodeDecodeError:
            continue

partes = []
for arq in sorted(glob.glob("dados/brutos/*")):
    if arq.endswith(".zip"):
        with zipfile.ZipFile(arq) as z:
            conteudos = [z.read(n) for n in z.namelist() if n.lower().endswith(".csv")]
    else:
        conteudos = [open(arq, "rb").read()]
    for c in conteudos:
        df = le_csv(c)
        df = df.rename(columns={k: padroniza(k) for k in df.columns})
        df = df[[k for k in df.columns if k]]
        df = df.loc[:, ~df.columns.duplicated()]
        partes.append(df)
        print(f"{os.path.basename(arq)}: {len(df):,} linhas")

base = pd.concat(partes, ignore_index=True)
preco = base["valor_venda"].str.replace(",", ".")
base["valor_venda"] = pd.to_numeric(preco, errors="coerce")
base["data_coleta"] = pd.to_datetime(base["data_coleta"], format="%d/%m/%Y",
                                     errors="coerce")
for col in ("uf", "municipio", "bairro", "produto", "bandeira"):
    base[col] = base[col].str.strip().str.upper()
base = base.drop_duplicates()

duckdb.sql("COPY base TO 'dados/precos.parquet' (FORMAT parquet)")
print(f"Total: {len(base):,} linhas -> dados/precos.parquet")