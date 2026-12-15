"""Selección exploratoria para repetir el ensayo según el apartado 5 del plan."""
from importlib import import_module
import pandas as pd
from ensayo import ROOT, leer, procesar

m = import_module("06_morfologia")
from matplotlib import pyplot as plt

OUT = ROOT/"results/fase7"
FIG = ROOT/"figures/fase7"
R = "rendimiento_t_ha"
NOTAS = [
    ("Objetivo","Priorizar cultivares para repetir en Vista Florida. El rendimiento inicial es el criterio principal. Sin índice ponderado ni inferencia de estabilidad ambiental."),
    ("Síntesis","Medias de cuatro parcelas de 100 dientes, incluidas las dos pérdidas totales. DE muestral entre bloques. Intervalos del 95 % del modelo aditivo de rendimiento en t/ha."),
    ("Conteos","Inicial y fichas son medias por 100 sembrados. Los totales y C5+ se suman sobre las parcelas incluidas. La diferenciación procede solo de fichas identificadas."),
    ("Calibre","C5+ desde 46 mm a los 30 días. Porcentaje agrupado sobre fichas. X significa deformidad o descarte. Sin X no garantiza venta. Se excluyeron 29 bulbos de exposición sin parcela."),
    ("Sensibilidad","Se retira un bloque completo por vez y se recalculan medias, puestos y proporciones. El puesto 1 indica el máximo observado. Los empates comparten puesto."),
    ("Contrastes","Tukey para las 15 diferencias A menos B en t/ha. Pares de dientes exploratorios por 100 sembrados. Holm conjunto sobre las pruebas globales de fichas y con dientes.")
]


def resumen(a):
    d = a.groupby(m.T).agg(t_ha=(R,"mean"),DE_t_ha=(R,"std"),min_t_ha=(R,"min"),
        max_t_ha=(R,"max"),inicial=("bulbos_originales","mean"),fichas=("bulbos_asignados","mean"),
        con_dientes=("n_con_dientes","mean"),varios=("n_varios_dientes","mean"),
        total_fichas=("bulbos_asignados","sum"),C5_mas=("c5_mas","sum"),
        C5_sin_X=("c5_sin_x","sum"),bloques_C5=("c5_mas",lambda x:x.gt(0).sum()))
    d["pct_C5"] = 100*d.C5_mas/d.total_fichas
    for k in ["t_ha","inicial","fichas","con_dientes","pct_C5"]:
        d["puesto_"+k] = d[k].rank(method="min",ascending=False).astype(int)
    return d.reset_index().sort_values("puesto_t_ha")


def analizar():
    u,c,b = procesar(*leer()).values()
    prod = m.fase5.dbca.analizar(u)
    mor = m.analizar(u,c,b)
    a = mor["Parcelas"].merge(u[["codigo_parcela",R,"bulbos_originales"]],on="codigo_parcela",validate="1:1")
    s = resumen(a).merge(prod["Medias"].rename(columns={"codigo":"tratamiento"})[
        ["tratamiento","IC95_inf","IC95_sup"]],on="tratamiento",validate="1:1")
    sens = pd.concat([resumen(a[a.bloque!=k]).assign(omitido=k) for k in sorted(a.bloque.unique())])
    return {"Síntesis":s,"Parcelas":a,"Sensibilidad":sens[["omitido",*s.columns[:-2]]],
            "ANOVA":prod["ANOVA"],"Tukey rendimiento":prod["Tukey"],"Global conteos":mor["Global"],
            "Tukey dientes":mor["Pares"]}


def informe(d):
    s,a = d["Síntesis"],d["Parcelas"]
    fig = plt.figure(figsize=(12,8))
    tinta,verde = "#153953","#00776d"
    def linea(y,t,size=12,color=tinta):
        fig.text(.06,y,t,fontsize=size,color=color,weight="bold" if size>13 else "normal")
    linea(.93,"VISTA FLORIDA    /    AJO 2026                                      FASE 07     •     SELECCIÓN PARA REENSAYO",11,verde)
    linea(.85,"Blanco INIA y Santeño destacan por razones distintas",21)
    linea(.79,"Cada punto representa una parcela. La raya negra marca el promedio de cuatro bloques, incluidos los ceros.")
    for i,(k,label) in enumerate([(R,"Rendimiento inicial (t/ha)"),("n_con_dientes","Con dientes por 100"),("c5_mas","Calibre ≥ 5 por 100")]):
        ax = fig.add_axes([.19+i*.265,.407,.22,.30])
        for j,t in enumerate(s.tratamiento):
            v = a[a.tratamiento==t].sort_values("bloque")[k]
            ax.scatter(v,[j-.18,j-.06,j+.06,j+.18],color=verde,s=28)
            ax.vlines(v.mean(),j-.31,j+.31,color=tinta,lw=2.5)
        ax.set(yticks=range(6),yticklabels=s.cultivar if i==0 else [""]*6,title=label)
        ax.invert_yaxis()
        ax.spines[:].set_visible(False)
        ax.grid(axis="x",alpha=.17)
    linea(.31,"Qué conviene validar en la siguiente campaña",16,verde)
    linea(.253,"Blanco INIA tuvo la mayor media. Su ventaja sobre Santeño fue de 0,38 t/ha (IC de Tukey del 95 % de −0,19 a 0,95).",11)
    linea(.21,"Santeño varió menos entre bloques y aportó 20,5 bulbos más con dientes por cada 100 sembrados que Blanco INIA.",11)
    linea(.167,"Chino merece seguimiento por tamaño. Sin el bloque 4, su frecuencia de C5+ baja de 11/112 (9,82 %) a 2/77 (2,60 %).",11)
    linea(.078,"La selección para exposición limita la comparación de calibres. Una campaña en un sitio no permite estimar estabilidad entre ambientes.",10,verde)
    fig.savefig(OUT/"Adaptabilidad_2026.pdf")
    fig.savefig(FIG/"perfiles.png",dpi=160)
    plt.close(fig)


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    FIG.mkdir(parents=True,exist_ok=True)
    d = analizar()
    m.exportar(d,OUT,"Adaptabilidad_2026.xlsx",NOTAS,"Fase 7")
    informe(d)
