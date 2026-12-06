# Monta o painel interativo do Excel (cards, gráficos e seletor de cidade) a partir de saida/combustiveis_resumo.xlsx
# Uso: python montar_painel.py
import pandas as pd, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as L

SRC="saida/combustiveis_resumo.xlsx"
OUT="saida/painel_combustiveis.xlsx"
NAV="0B1F3A"; CARD="F3F5F9"; GREEN="2E9E5B"; ORANGE="F28C28"; GREY="B0B7C3"; BLUE="1D9BF0"; INK="0F172A"; MUT="64748B"
abas={a:pd.read_excel(SRC,a) for a in ["estados","cidades_uf","bandeiras","brasil_mes"]}

wb=openpyxl.Workbook(); P=wb.active; P.title="Painel"
for nome,df in abas.items():
    ws=wb.create_sheet(nome); ws.append(list(df.columns))
    for row in df.itertuples(index=False): ws.append([v.to_pydatetime() if hasattr(v,"to_pydatetime") else v for v in row])
    for c in ws[1]: c.font=Font(bold=True)
    for col in range(1,ws.max_column+1): ws.column_dimensions[L(col)].width=16
    for r in ws.iter_rows(min_row=2):
        for c in r:
            if hasattr(c.value,"year"): c.number_format="mmm/yy"
C=wb.create_sheet("calc")
n={k:len(v)+1 for k,v in abas.items()}

# ---- calc: ranking estados (ordem fixa, valores por fórmula)
e=abas["estados"]; ult=e.mes.max()
ordem=e[e.mes==ult].sort_values("paridade",ascending=False).uf.tolist()  # maior em cima no gráfico de barras invertido
C["A1"]="uf"; C["B1"]="paridade"; C["C1"]="Etanol compensa"; C["D1"]="Gasolina compensa"
for i,uf in enumerate(ordem, start=2):
    C[f"A{i}"]=uf
    C[f"B{i}"]=f'=AVERAGEIFS(estados!$E$2:$E${n["estados"]},estados!$A$2:$A${n["estados"]},A{i},estados!$B$2:$B${n["estados"]},MAX(estados!$B$2:$B${n["estados"]}))'
    C[f"C{i}"]=f'=IF(B{i}<0.7,B{i},NA())'
    C[f"D{i}"]=f'=IF(B{i}>=0.7,B{i},NA())'
nE=len(ordem)+1
# ---- calc: evolução da cidade escolhida
meses=sorted(abas["cidades_uf"].mes.unique())
C["F1"]="mes"; C["G1"]="Gasolina"; C["H1"]="Etanol"
nc=n["cidades_uf"]
for i,m in enumerate(meses, start=2):
    C[f"F{i}"]=pd.Timestamp(m).to_pydatetime(); C[f"F{i}"].number_format="mmm/yy"
    for col,src in (("G","C"),("H","D")):
        C[f"{col}{i}"]=f'=IFERROR(AVERAGEIFS(cidades_uf!${src}$2:${src}${nc},cidades_uf!$A$2:$A${nc},Painel!$K$6,cidades_uf!$B$2:$B${nc},F{i}),NA())'
nM=len(meses)+1
# ---- calc: lista de cidades
cid=sorted(abas["cidades_uf"].municipio.unique())
C["K1"]="municipios"
for i,m in enumerate(cid, start=2): C[f"K{i}"]=m
# ---- calc: bandeiras (últimos 6 meses, redes com 30+ postos)
b=abas["bandeiras"]; l=b[b.mes>=b.mes.max()-pd.DateOffset(months=5)]
band=l.groupby("bandeira").agg(postos=("postos","max"),g=("gasolina","mean")).query("postos>=30").sort_values("g",ascending=False).index.tolist()
C["M1"]="bandeira"; C["N1"]="gasolina"
nb=n["bandeiras"]
for i,x in enumerate(band, start=2):
    C[f"M{i}"]=x
    C[f"N{i}"]=f'=AVERAGEIFS(bandeiras!$D$2:$D${nb},bandeiras!$A$2:$A${nb},M{i},bandeiras!$B$2:$B${nb},">="&EDATE(MAX(bandeiras!$B$2:$B${nb}),-5))'
nB=len(band)+1

# ---- Painel: layout
P.sheet_view.showGridLines=False
widths={"A":2,"B":30,"C":2,"D":30,"E":2,"F":30,"G":2,"H":30,"I":3,"J":2,"K":26}
for k,v in widths.items(): P.column_dimensions[k].width=v
fill=lambda c: PatternFill("solid",fgColor=c)
for r in range(1,4):
    for c in range(1,12): P.cell(r,c).fill=fill(NAV)
P["B2"]="Etanol ou gasolina? Os preços dos postos no Brasil"
P["B2"].font=Font(size=20,bold=True,color="FFFFFF")
P["B3"]="Fonte: ANP, Série Histórica de Preços de Combustíveis · jan/2025 a out/2026 · 737 mil coletas · SQL (DuckDB) + Python + Excel"
P["B3"].font=Font(size=9,color="B0C4DE")
P.row_dimensions[1].height=8; P.row_dimensions[2].height=34; P.row_dimensions[3].height=20
for c in range(1,12): P.cell(4,c).fill=fill(BLUE)
P.row_dimensions[4].height=3

nbm=n["brasil_mes"]
def media(prod): return f'=AVERAGEIFS(brasil_mes!$C$2:$C${nbm},brasil_mes!$B$2:$B${nbm},"{prod}",brasil_mes!$A$2:$A${nbm},MAX(brasil_mes!$A$2:$A${nbm}))'
ne=n["estados"]
nc_=n["cidades_uf"]
def cid_(col): return f'=IFERROR(AVERAGEIFS(cidades_uf!${col}$2:${col}${nc_},cidades_uf!$A$2:$A${nc_},$K$6,cidades_uf!$B$2:$B${nc_},MAX(cidades_uf!$B$2:$B${nc_})),"–")'
cards=[("B",'="Gasolina em "&$K$6&" (out/26)"',cid_("C"),'"R$" #,##0.00',ORANGE),
       ("D",'="Etanol em "&$K$6&" (out/26)"',cid_("D"),'"R$" #,##0.00',GREEN),
       ("F",'=IF(ISNUMBER(F7),IF(F7<0.7,"Paridade: etanol compensa ✔","Paridade: melhor gasolina"),"Paridade")','=IFERROR(D7/B7,"–")',"0.0%",BLUE),
       ("H",'="Meses em que o etanol compensou em "&$K$6',f'=COUNTIFS(cidades_uf!$A$2:$A${nc_},$K$6,cidades_uf!$E$2:$E${nc_},"<"&0.7)&" de "&COUNTIFS(cidades_uf!$A$2:$A${nc_},$K$6)',"@",GREEN)]
P.row_dimensions[5].height=10; P.row_dimensions[6].height=22; P.row_dimensions[7].height=44; P.row_dimensions[8].height=10
for col,lbl,f,fmt,cor in cards:
    for r in (6,7):
        cell=P[f"{col}{r}"]; cell.fill=fill(CARD)
        cell.border=Border(left=Side(style="thick",color=cor))
        cell.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True)
    P[f"{col}6"]=lbl; P[f"{col}6"].font=Font(size=9,color=MUT)
    P[f"{col}7"]=f; P[f"{col}7"].font=Font(size=24,bold=True,color=INK); P[f"{col}7"].number_format=fmt

# seletor de cidade
P["K6"]="Escolha a cidade (SP):"; P["K6"].font=Font(size=9,color=MUT)
P["K7"].value=None
P["K6"].alignment=Alignment(vertical="bottom")
P["K6"].value="Escolha a cidade (SP):"
# put selection in K6? use K6 label at K5? keep: label K5, select K6
P["K5"]="Escolha a cidade (SP):"; P["K5"].font=Font(size=9,color=MUT)
P["K6"]="SAO PAULO"; P["K6"].font=Font(size=12,bold=True,color=INK); P["K6"].fill=fill("FFF4CC")
P["K6"].border=Border(*(Side(style="thin",color=GREY),)*4)
dv=DataValidation(type="list",formula1=f"=calc!$K$2:$K${len(cid)+1}",allow_blank=False); P.add_data_validation(dv); dv.add("K6")
P["K7"]="↑ escolha na lista: os cards e o gráfico mudam"; P["K7"].font=Font(size=8,italic=True,color=MUT); P["K7"].alignment=Alignment(wrap_text=True,vertical="top")

def clean(ch):
    ch.legend=None
    ch.graphical_properties=GraphicalProperties(ln=LineProperties(noFill=True))
    return ch
# gráfico 1: barras por estado
bc=BarChart(); bc.type="bar"; bc.grouping="clustered"; bc.overlap=100; bc.gapWidth=40
bc.add_data(Reference(C,min_col=2,min_row=1,max_row=nE),titles_from_data=True)
bc.set_categories(Reference(C,min_col=1,min_row=2,max_row=nE))
from openpyxl.chart.marker import DataPoint
par=e[e.mes==ult].set_index("uf").paridade
s0=bc.series[0]; s0.graphicalProperties.solidFill=GREY; s0.graphicalProperties.line.noFill=True
for i,uf in enumerate(ordem):
    pt=DataPoint(idx=i); pt.graphicalProperties.solidFill=GREEN if par[uf]<0.7 else GREY
    pt.graphicalProperties.line.noFill=True; s0.dPt.append(pt)
for s in bc.series:
    s.dLbls=DataLabelList(); s.dLbls.showVal=True; s.dLbls.numFmt="0.0%"; s.dLbls.position="outEnd"
    for a in ("showSerName","showCatName","showLegendKey","showPercent"): setattr(s.dLbls,a,False)
bc.title="Etanol compensa em 9 estados (out/26)"
bc.x_axis.delete=False; bc.y_axis.delete=True
bc.y_axis.scaling.min=0.5; bc.y_axis.scaling.max=0.95; bc.y_axis.majorGridlines=None
bc.x_axis.tickLblPos="low"
bc.legend=None
bc.height=17; bc.width=11.6
P.add_chart(bc,"B10")
from openpyxl.formatting.rule import CellIsRule
P.conditional_formatting.add("F7",CellIsRule(operator="lessThan",formula=["0.7"],font=Font(size=24,bold=True,color=GREEN)))
P.conditional_formatting.add("F7",CellIsRule(operator="greaterThanOrEqual",formula=["0.7"],font=Font(size=24,bold=True,color="C0392B")))
# gráfico 2: evolução
lc=LineChart(); lc.add_data(Reference(C,min_col=7,max_col=8,min_row=1,max_row=nM),titles_from_data=True)
lc.set_categories(Reference(C,min_col=6,min_row=2,max_row=nM))
for s,cor in zip(lc.series,(ORANGE,GREEN)):
    s.graphicalProperties.line.solidFill=cor; s.graphicalProperties.line.width=28000; s.smooth=False; s.marker.symbol="none"
lc.title="Gasolina x etanol mês a mês (cidade escolhida)"
lc.y_axis.number_format='"R$" 0.00'; lc.y_axis.majorGridlines=None; lc.x_axis.number_format="mmm/yy"
lc.x_axis.delete=False; lc.y_axis.delete=False
lc.legend.position="t"; lc.height=8.3; lc.width=11.6
lc.y_axis.scaling.min=3.0
P.add_chart(lc,"F10")
# gráfico 3: bandeiras
bb=BarChart(); bb.type="bar"; bb.gapWidth=40
bb.add_data(Reference(C,min_col=14,min_row=1,max_row=nB),titles_from_data=True)
bb.set_categories(Reference(C,min_col=13,min_row=2,max_row=nB))
bb.series[0].graphicalProperties.solidFill=NAV; bb.series[0].graphicalProperties.line.noFill=True
d=DataLabelList(); d.showVal=True; d.numFmt='"R$" 0.00'
for a in ("showSerName","showCatName","showLegendKey","showPercent"): setattr(d,a,False)
bb.series[0].dLbls=d
bb.title="Gasolina por bandeira (últimos 6 meses)"
bb.legend=None; bb.y_axis.delete=True; bb.y_axis.majorGridlines=None; bb.x_axis.delete=False
bb.y_axis.scaling.min=6.0
bb.height=8.3; bb.width=11.6
P.add_chart(bb,"F27")
P["B45"]="Paridade = preço do etanol ÷ preço da gasolina. Abaixo de 70%, o etanol rende mais por real gasto. Médias calculadas por cidade e mês. Estudo didático."
P["B45"].font=Font(size=8,italic=True,color=MUT)
for r in range(2,nE+1):
    for col in "BCD": C[f"{col}{r}"].number_format="0.0%"
for r in range(2,nM+1):
    for col in "GH": C[f"{col}{r}"].number_format='"R$" 0.00'
for r in range(2,nB+1): C[f"N{r}"].number_format='"R$" 0.00'
for ch in (bc,lc,bb):
    ch.title.overlay=False
    from openpyxl.chart.text import RichText
    from openpyxl.drawing.text import Paragraph, ParagraphProperties, CharacterProperties
    ch.title.tx.rich.p[0].pPr=ParagraphProperties(defRPr=CharacterProperties(sz=1200,b=True))
    for r in ch.title.tx.rich.p[0].r: r.rPr=CharacterProperties(sz=1200,b=True)
C.sheet_state="hidden"
P.page_setup.orientation="landscape"; P.sheet_properties.pageSetUpPr.fitToPage=True; P.page_setup.fitToWidth=1; P.page_setup.fitToHeight=1
P.print_area="A1:K46"
wb.calculation.fullCalcOnLoad=True
wb.save(OUT); print("ok",OUT)
