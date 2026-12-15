"""Diferenciación, morfología y calibre a los 30 días."""
from importlib import import_module
import numpy as np
import pandas as pd
from ensayo import ROOT, leer, procesar, exigir

fase5 = import_module("05_establecimiento")
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

OUT = ROOT/"results/fase6"
FIG = ROOT/"figures/fase6"
TABLA = pd.read_csv(ROOT/"data/raw/calibre_mercosur_coma.csv")
T = ["tratamiento","cultivar"]
P = T+["bloque","codigo_parcela"]
V = ["diametro_ecuatorial_mm","diametro_polar_mm","peso_bulbo_g","n_dientes","indice_forma"]


def clasificar(mm):
    exigir(np.isfinite(mm).all() and (mm>0).all(),"Diámetro inválido")
    entero = np.floor(mm).astype(int)
    reglas = [entero.between(r.valor_menor_mm,r.valor_mayor_mm) for r in TABLA.itertuples()]
    return np.select(reglas,TABLA.calibre.astype(str).tolist(),default="Fuera")


def analizar(u,c,b):
    b = b.copy()
    b["mm_entero"] = np.floor(b.diametro_ecuatorial_mm).astype(int)
    b["calibre"] = clasificar(b.diametro_ecuatorial_mm)
    b["c5_mas"] = b.calibre.isin(["5","6","7","8"]).astype(int)
    b["c5_sin_x"] = b.c5_mas*(1-b.x_registrada)
    b["c5_sin_x_multi"] = b.c5_sin_x*b.varios_dientes
    b["g_c5_mas"] = b.peso_bulbo_g*b.c5_mas
    b["g_c5_sin_x"] = b.peso_bulbo_g*b.c5_sin_x
    b["sin_dientes"] = 1-b.con_dientes
    campos = ["c5_mas","c5_sin_x","c5_sin_x_multi","g_c5_mas","g_c5_sin_x"]
    a = u[P+["bulbos_asignados","n_con_dientes","n_varios_dientes","n_sin_dientes",
             "n_x_registrada","peso_fichas_30d_g"]].copy()
    a = a.join(b.groupby("codigo_parcela")[campos].sum(),on="codigo_parcela")
    a[campos] = a[campos].fillna(0)
    for k in ["n_varios_dientes","n_sin_dientes","n_x_registrada","c5_mas","c5_sin_x"]:
        a[k+"_pct"] = 100*a[k]/a.bulbos_asignados.replace(0,np.nan)
    resumen = a.groupby(T).mean(numeric_only=True).drop(columns="codigo_parcela")
    resumen["parcelas_productivas"] = a.bulbos_asignados.gt(0).groupby(a.tratamiento).sum().values
    resumen = resumen.join(b.groupby(P)[V].mean().groupby(T).mean())
    def grados(keys):
        idx = pd.MultiIndex.from_tuples([(*g,j) for g in b.groupby(keys).groups
                                       for j in ["Fuera",*TABLA.calibre.astype(str)]],names=keys+["calibre"])
        d = b.groupby(keys+["calibre"]).agg(n=("id_bulbo","size"),n_x=("x_registrada","sum"),
            sin_dientes=("sin_dientes","sum"),multi=("varios_dientes","sum"),peso_g=("peso_bulbo_g","sum"))
        d = d.reindex(idx,fill_value=0)
        for k in ["n","peso_g"]:
            d[k+"_pct"] = 100*d[k]/d.groupby(level=keys)[k].transform("sum")
        return d.reset_index()
    tot = b.groupby(T).agg(n=("id_bulbo","size"),peso_g=("peso_bulbo_g","sum")).join(b.groupby(T)[campos].sum())
    for k in campos:
        tot[k+"_pct"] = 100*tot[k]/tot["peso_g" if k.startswith("g_") else "n"]
    detalles = []
    for k in V+["dientes_positivos"]:
        s = b.groupby(P)[k] if k in V else b[b.n_dientes>0].groupby(P).n_dientes
        d = s.agg(["count","mean","median","min","max"])
        d["Q1"],d["Q3"] = s.quantile(.25),s.quantile(.75)
        detalles.append(d.assign(variable=k,RIQ=d.Q3-d.Q1))
    c = c[P+["numero_cosecha","fecha_cosecha","peso_total_bulbos_g","n_fichas_asignadas"]].copy()
    c["peso_inicial_pct"] = 100*c.peso_total_bulbos_g/c.groupby(P).peso_total_bulbos_g.transform("sum").replace(0,np.nan)
    f = fase5.analizar(u,incluir_dientes=True)
    return {"Cultivares":resumen.reset_index(),"Umbral":tot.reset_index(),"Calibres":grados(T),
            "Global":f["Global"],**{k:f[k].query("Fuente=='Con dientes'") for k in ["Medias","Pares"]},
            "Parcelas":a,"Biometría":pd.concat(detalles).reset_index(),"Calibre por parcela":grados(P),
            "Fechas":c,"Tabla 2025":TABLA,"Bulbos":b}


NOTAS = [
    ("Cultivares","Medias de cuatro parcelas por cultivar. Los conteos equivalen a bulbos por 100 sembrados. Porcentajes y biometría promedian parcelas productivas con igual peso."),
    ("Umbral","Totales agrupados de las fichas a 30 días. C5 o superior por diámetro, luego sin X y finalmente sin X con dos o más dientes. Porcentajes sobre todas las fichas o su peso. Sin certificación sanitaria."),
    ("Calibres","Diámetro ecuatorial en mm truncado hacia abajo según 2025. Fuera indica menos de 25 o al menos 86 mm. Se conservan las X en su calibre. Multi indica dos o más dientes."),
    ("Global","Bloques completos. Holm para fichas y con dientes, como en fase 5. Inicial es sensibilidad. Permutación bajo asignación libre dentro de bloque."),
    ("Medias y pares","Al menos un diente por 100 sembrados. IC del 95 % individuales para medias y simultáneos de Tukey para 15 diferencias exploratorias."),
    ("Biometría","Dos fechas combinadas por parcela. Índice de forma polar/ecuatorial. Dientes positivos excluye ceros. Guion en dientes equivale a cero. X indica deformidad o descarte."),
    ("Fechas","Pesos de lote al cosechar. Los porcentajes se calculan dentro de parcela. No aplicar proporciones de peso a 30 días al lote inicial."),
    ("Cobertura","714 fichas identificadas. Quedan fuera 29 bulbos seleccionados para exposición sin parcela. El déficit neto adicional de 67 limita la interpretación. Vacío indica dato no disponible o proporción indefinida.")
]
def exportar(datos, destino=OUT, archivo="Morfologia_calibres_2026.xlsx", notas=NOTAS, fase="Fase 6"):
    with pd.ExcelWriter(destino/archivo,engine="xlsxwriter") as writer:
        libro=writer.book
        texto=libro.add_format({"text_wrap":True,"valign":"vcenter"})
        decimal=libro.add_format({"num_format":"0.0000"})
        prob=libro.add_format({"num_format":"0.00000000"})
        for nombre,d in {"Guía":pd.DataFrame(notas,columns=[fase,"Criterios de lectura"]),**datos}.items():
            if nombre!="Guía":
                d.to_csv(destino/(nombre.lower().replace(" ","_")+".csv"),index=False,float_format="%.12g")
            d.to_excel(writer,sheet_name=nombre,index=False)
            s=writer.sheets[nombre]
            s.add_table(0,0,len(d),len(d.columns)-1,{"columns":[{"header":c} for c in d],"style":"Table Style Medium 4"})
            s.freeze_panes(1,1)
            s.set_landscape()
            s.fit_to_pages(1,0)
            for j,c in enumerate(d):
                fmt=prob if c.startswith("p_") else decimal if d[c].dtype.kind=="f" else None
                s.set_column(j,j,max(len(c)+5,23 if d[c].dtype==object else 17),fmt)
            if nombre=="Guía":
                s.set_column(0,0,24,texto)
                s.set_column(1,1,98,texto)
                for i in range(1,len(d)+1):
                    s.set_row(i,54)


def informe(d):
    b,a = d["Bulbos"],d["Parcelas"]
    nombres = d["Cultivares"].cultivar.tolist()
    y = np.arange(6)
    azul,verde = "#163852","#007b72"
    plt.rcParams.update({"axes.spines.top":False,"axes.spines.right":False,
                         "axes.spines.left":False,"text.color":azul,"axes.labelcolor":azul})
    with PdfPages(OUT/"Informe_calibres_2026.pdf") as pdf:
        def pagina(i,titulo,sub):
            fig = plt.figure(figsize=(12,7.6))
            fig.text(.06,.926,f"VISTA FLORIDA    /    AJO 2026      •      FASE 06                                      {i}   /   3",color=verde,weight="bold")
            fig.text(.06,.85,titulo,fontsize=22,weight="bold")
            fig.text(.06,.795,sub,fontsize=12)
            return fig

        def cerrar(nota,nombre):
            fig.text(.06,.055,nota,fontsize=10,linespacing=1.55)
            pdf.savefig(fig)
            fig.savefig(FIG/(nombre+".png"),dpi=155)
            plt.close(fig)

        fig = pagina(1,"25 de 714 bulbos alcanzaron el calibre 5 o superior",
                     "Diámetro ecuatorial a los 30 días    •    84 bajo 25 mm, 387 en C3, 218 en C4, 24 en C5 y 1 en C6.")
        ax = fig.add_axes([.20,.26,.52,.42])
        izq = np.zeros(6)
        for k,l,color in zip(["Fuera","3","4","5","6"],["<25 mm","C3","C4","C5","C6"],
                             ["#ced7dd","#83cfbd",verde,"#e69330","#933f16"]):
            v = d["Calibres"].query("calibre==@k").n_pct.values
            ax.barh(y,v,left=izq,color=color,label=l,height=.62)
            izq += v
        ax.set(yticks=y,yticklabels=nombres,xlim=(0,100),xlabel="Porcentaje de fichas del cultivar")
        ax.invert_yaxis()
        ax.legend(ncol=5,loc="lower left",bbox_to_anchor=(0,1),frameon=False)
        for x,titulo,valores in [ (109,"Total",d["Umbral"].n),(125,"C5+",d["Umbral"].c5_mas),
                                  (141,"C5+ sin X",d["Umbral"].c5_sin_x)]:
            ax.text(x,-.85,titulo,ha="center",weight="bold")
            for j,v in enumerate(valores):
                ax.text(x,j,str(v),ha="center",va="center")
        cerrar("El umbral de 2025 empieza en 46 mm. De los 25 bulbos, 6 llevan X y 19 carecen de esa marca. De estos últimos, 16 tienen varios dientes.\nLos 25 suman 677 g de los 9 241,63 g evaluados. La selección para exposición limita la representatividad de estos porcentajes.\nEl único calibre 6 corresponde a Blanco INIA, parcela 306, primera cosecha, ficha 04 (61,64 mm). No hubo calibres 7 u 8.","01_calibres")

        fig = pagina(2,"Santeño registró más bulbos con dientes por parcela",
                     "Promedios por 100 dientes sembrados   •   Cuatro bloques por cultivar, incluidas las dos parcelas con mortalidad total.")
        ax = fig.add_axes([.20,.25,.72,.44])
        for offset,k,l,color in [(-.17,"n_con_dientes","Al menos un diente",verde),(.17,"n_varios_dientes","Dos o más",azul)]:
            v = d["Cultivares"][k]
            ax.barh(y+offset,v,height=.29,label=l,color=color)
            for j,n in enumerate(v):
                ax.text(n+.6,j+offset,f"{n:g}".replace(".",","),va="center")
        ax.set(yticks=y,yticklabels=nombres,xlim=(0,51))
        ax.invert_yaxis()
        ax.legend(ncol=2,loc="lower left",bbox_to_anchor=(0,1),frameon=False)
        cerrar("596 fichas registran al menos un diente. De ellas, 112 tienen uno y 484 tienen varios. Otras 118 registran cero.\nPara al menos un diente, F(5, 15) = 7,98 y p ajustado por Holm = 0,00076. Santeño superó a los otros cinco en los pares de Tukey.\nLa diferencia frente a Blanco INIA fue de 20,5 bulbos por 100 sembrados (IC simultáneo del 95 % de 2,21 a 38,79).","02_dientes")

        fig = pagina(3,"Morfología de las 22 parcelas productivas",
                     "Las cajas resumen bulbos individuales. Cada punto naranja representa la media de una parcela, agrupando las dos cosechas.")
        for i,(k,titulo) in enumerate(zip(V,["Ecuatorial (mm)","Polar (mm)","Peso (g)","Dientes","Polar / ecuatorial"])):
            ax = fig.add_axes([.178+.164*i,.25,.143,.46])
            for j,(_,g) in enumerate(b.groupby("tratamiento")):
                ax.boxplot(g[k],positions=[j],orientation="horizontal",widths=.55,patch_artist=True,
                           boxprops=dict(facecolor="#bfe4db",edgecolor=verde),medianprops=dict(color=azul),
                           flierprops=dict(markersize=2))
                m = g.groupby("bloque")[k].mean()
                ax.scatter(m,j+np.linspace(-.17,.17,len(m)),s=15,color="#ca5816",zorder=4)
            ax.set(yticks=y,yticklabels=nombres if not i else [""]*6,title=titulo)
            ax.invert_yaxis()
            ax.locator_params(axis="x",nbins=4)
        cerrar("La línea central indica la mediana y la caja abarca el 50 % central. Los bigotes se extienden hasta 1,5 rangos intercuartílicos.\nDonajus y Kyan aportan tres parcelas productivas cada uno. Los demás aportan cuatro. Las comparaciones morfológicas son descriptivas.\nLos pesos individuales se midieron 30 días después del pesaje inicial. No se estimó rendimiento comercial por hectárea.","03_morfologia")


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    FIG.mkdir(parents=True,exist_ok=True)
    datos = analizar(*procesar(*leer()).values())
    exportar(datos)
    informe(datos)
