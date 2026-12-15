"""Fase 3. Ejecutar desde cualquier directorio con Python 3.12."""
import os
import tempfile
import numpy as np
import pandas as pd
from scipy.stats import t
from ensayo import ROOT, leer, procesar, exigir

os.environ.setdefault("MPLCONFIGDIR", tempfile.mkdtemp())
os.environ.setdefault("XDG_CACHE_HOME", os.environ["MPLCONFIGDIR"])
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap

OUT = ROOT / "results/fase3"
FIG = ROOT / "figures/fase3"
NAVY, GREEN, GOLD = "#17324a", "#00796d", "#d68529"
Y = "rendimiento_t_ha"
M = ["peso_bulbo_g","diametro_ecuatorial_mm","diametro_polar_mm","n_dientes","indice_forma"]


def resumen(df, claves, variables):
    filas = []
    for grupo, datos in df.groupby(claves, sort=True):
        for var in variables:
            x = datos[var].dropna()
            n = len(x)
            media, de = x.mean(), x.std()
            q1, q3 = x.quantile([.25,.75])
            ee = de/np.sqrt(n) if n > 1 else np.nan
            margen = t.ppf(.975,n-1)*ee if n>1 else np.nan
            filas.append([*grupo,var,n,media,x.median(),de,ee,x.min(),q1,q3,x.max(),
                          q3-q1,100*de/media if media>0 else np.nan,media-margen,media+margen])
    return pd.DataFrame(filas,columns=claves+[
        "variable","n","media","mediana","DE","EE","min","Q1","Q3","max","RIC","CV_pct","IC95_inf","IC95_sup"])


def tablas(u,c,b):
    u = u.sort_values(["tratamiento","bloque"]).copy()
    u["n_un_diente"] = u.n_con_dientes-u.n_varios_dientes
    u["marca_x_pct"] = 100*u.n_x_registrada/u.bulbos_asignados.replace(0,np.nan)
    primera = c[c.numero_cosecha==1].set_index("ue_id").peso_total_bulbos_g
    u["peso_c1_pct"] = 100*u.ue_id.map(primera)/u.peso_total_bulbos_g.replace(0,np.nan)
    variables = [Y,"peso_total_bulbos_g","bulbos_originales","fichas_por_100",
                 "con_dientes_por_100","n_varios_dientes","sin_dientes_pct","marca_x_pct",
                 "peso_c1_pct"]+["media_"+m for m in M]
    grupos = ["tratamiento","cultivar"]
    balance = u.groupby(grupos).agg(
        parcelas=("ue_id","size"),productivas=("media_peso_bulbo_g","count"),
        peso_lote_g=("peso_total_bulbos_g","sum"),media_t_ha=(Y,"mean"),DE_t_ha=(Y,"std"),
        original=("bulbos_originales","sum"),fichas=("bulbos_asignados","sum"),
        sin_dientes=("n_sin_dientes","sum"),un_diente=("n_un_diente","sum"),
        dos_o_mas=("n_varios_dientes","sum"),marca_X=("n_x_registrada","sum")).reset_index()
    balance["CV_pct"] = 100*balance.DE_t_ha/balance.media_t_ha
    balance["con_dientes_pct_fichas"] = 100*(1-balance.sin_dientes/balance.fichas)
    por_fecha = c.groupby(grupos+["fecha_cosecha"]).agg(
        parcelas=("ue_id","size"),fichas=("n_fichas_asignadas","sum"),
        peso_lote_g=("peso_total_bulbos_g","sum"),media_g_parcela=("peso_total_bulbos_g","mean")).reset_index()
    intra = resumen(b,["ue_id","codigo_parcela","cultivar"],M).drop(columns=["EE","IC95_inf","IC95_sup"])
    return {"Balance":balance,"Cultivar":resumen(u,grupos,variables),
            "Bloque":resumen(u,["bloque"],variables),"Parcelas":u,
            "Dentro_parcela":intra,"Fechas":por_fecha,"Lotes":c}


def excel(datos):
    notas = [
        ("Diseño","Vista Florida 2026. Seis cultivares en cuatro bloques. Unidad experimental de 6 m² y 100 dientes sembrados."),
        ("Balance","Peso inicial de ambos lotes. Los porcentajes de fichas agrupadas ponderan cada bulbo por igual."),
        ("Cultivar y Bloque","Cada parcela pesa igual. n cuenta parcelas con datos. Los bloques reúnen cultivares distintos."),
        ("Precisión","DE muestral, EE = DE/√n. IC del 95 % con t de Student y n−1 grados de libertad. Son intervalos descriptivos sin ajuste por bloques. No usar para contrastes."),
        ("Dispersión","Q1 y Q3 son cuartiles. RIC = Q3 − Q1. CV = 100 × DE/media, vacío si la media es cero. Interpretar con cautela en proporciones y medias pequeñas."),
        ("Parcelas","101 y 201 aportan cero a producción y conteos. Las medias individuales y fracciones con denominador cero quedan vacías."),
        ("Dentro_parcela","Distribución de submuestras en 22 parcelas productivas. Peso en g a los 30 días, diámetros en mm e índice polar / ecuatorial."),
        ("Fechas y Lotes","Dos recolecciones de las mismas parcelas. peso_c1_pct expresa la fracción del peso inicial recolectada el 16 de septiembre."),
        ("Cobertura","714 fichas asignadas, 29 de exposición excluidas y saldo neto de 67 respecto de 810. Fichas por 100 sembrados no equivale a supervivencia."),
        ("Interpretación","Cero dientes indica ausencia de diferenciación. X agrupa deformes y descartes. Una ficha sin X no acredita calidad comercial."),
        ("Alcance","Los intervalos pueden exceder los límites físicos. Se muestran sin recorte. No se han probado diferencias ni estabilidad entre campañas.")]
    with pd.ExcelWriter(OUT/"Descriptivos_2026.xlsx", engine="xlsxwriter") as writer:
        libro = writer.book
        decimal = libro.add_format({"num_format":"0.000"})
        texto = libro.add_format({"text_wrap":True,"valign":"vcenter"})
        for nombre,d in {"Guía":pd.DataFrame(notas,columns=["Ajo 2026","Lectura de las tablas"]),**datos}.items():
            d.to_excel(writer,sheet_name=nombre,index=False)
            s=writer.sheets[nombre]
            s.freeze_panes(1,1 if nombre=="Guía" else 2)
            s.add_table(0,0,len(d),len(d.columns)-1,{"columns":[{"header":col} for col in d],"style":"Table Style Medium 4"})
            for j,col in enumerate(d):
                ancho=max(15,len(col)+5)
                if d[col].dtype==object:
                    ancho=max(ancho,min(55,d[col].astype(str).str.len().max()+3))
                s.set_column(j,j,ancho,decimal if d[col].dtype.kind=="f" else None)
            if nombre=="Guía":
                s.set_column(0,0,25,texto)
                s.set_column(1,1,93,texto)
                for i in range(1,len(d)+1):
                    s.set_row(i,48)
            s.set_landscape()
            s.fit_to_pages(1,0)
            s.repeat_rows(0)


def figuras(datos):
    u=datos["Parcelas"]
    z=datos["Balance"]
    labels=z.cultivar.tolist()
    y=np.arange(6)
    plt.rcParams.update({"font.size":11,"text.color":NAVY,"axes.labelcolor":NAVY,
                         "xtick.color":NAVY,"ytick.color":NAVY,"axes.spines.top":False,
                         "axes.spines.right":False,"axes.spines.left":False,"axes.spines.bottom":False})

    def pagina(i,titulo,sub,nota):
        fig=plt.figure(figsize=(11.7,8.3))
        fig.text(.06,.94,f"EEA VISTA FLORIDA     /     AJO 2026      •      FASE 3                                    {i:02}     /     04",color=GREEN,weight="bold")
        fig.text(.06,.86,titulo,fontsize=22,weight="bold")
        fig.text(.06,.81,sub,fontsize=12)
        fig.text(.06,.048,nota,fontsize=10,linespacing=1.5)
        return fig

    def eje(ax):
        ax.set_yticks(y,labels)
        ax.set_ylim(5.6,-.6)
        ax.tick_params(length=0,pad=9)
        ax.set_axisbelow(True)
        ax.grid(axis="x",color="#dce5e6")

    with PdfPages(OUT/"Informe_descriptivo_2026.pdf",metadata={"CreationDate":None}) as pdf:
        def guardar(fig,nombre):
            pdf.savefig(fig)
            fig.savefig(FIG/(nombre+".png"),dpi=240)
            plt.close(fig)

        fig=pagina(1,"Rendimiento total por cultivar","Las cuatro parcelas de cada cultivar se muestran por separado. El rombo indica la media.",
                   "Blanco INIA obtuvo la media más alta. Santeño presentó la menor dispersión entre bloques.\nPesos iniciales de las dos cosechas, incluidos descartes y parcelas con producción cero. Comparación descriptiva.")
        ax=fig.add_axes([.23,.20,.67,.50]);eje(ax)
        for i,(bloque,d) in enumerate(u.groupby("bloque")):
            ax.scatter(d[Y],y+(i-1.5)*.088,s=55,color=["#40978f","#4b78ab","#cf852a","#9b6082"][i],label=bloque)
        ax.scatter(z.media_t_ha,y,marker="D",s=80,color=NAVY,edgecolor="white",label="Media")
        for i,v in enumerate(z.media_t_ha):
            ax.text(2.78,i,f"{v:.3f}".replace(".",","),va="center",weight="bold")
        ax.set(xlim=(-.08,3.1),xlabel="Rendimiento (t/ha)")
        ax.legend(ncol=5,loc="lower left",bbox_to_anchor=(0,1.02),frameon=False)
        guardar(fig,"01_rendimiento")

        fig=pagina(2,"Distribución del rendimiento en las 24 parcelas","Cada celda indica el código de parcela, el cultivar y el rendimiento en t/ha.",
                   "El orden sigue la numeración de las parcelas dentro de cada bloque. No representa coordenadas geográficas.\nLas parcelas 101 y 201 registraron mortalidad total. Los tonos más oscuros indican mayor rendimiento.")
        ax=fig.add_axes([.12,.31,.80,.42])
        d=u.sort_values("codigo_parcela")
        ax.imshow(d[Y].to_numpy().reshape(4,6),aspect="auto",vmin=0,cmap=LinearSegmentedColormap.from_list("lote",["#f1f6ed","#72bfad","#00535a"]))
        for i,row in enumerate(d.itertuples()):
            ax.text(i%6,i//6,f"{row.codigo_parcela} · {row.tratamiento}\n{row.rendimiento_t_ha:.3f}".replace(".",","),ha="center",va="center",color="white" if row.rendimiento_t_ha>1.55 else NAVY,weight="bold")
        ax.set_yticks(range(4),["B1","B2","B3","B4"]);ax.set_xticks([])
        for i,v in enumerate(labels):
            fig.text(.13+.28*(i%3),.24-.046*(i//3),f"T{i+1}   {v}")
        guardar(fig,"02_parcelas")

        fig=pagina(3,"Dientes por bulbo en las 714 fichas","Los segmentos indican cantidades de bulbos. A la derecha se muestra el total evaluado.",
                   "En Blanco INIA, 105 de 205 bulbos no presentaron dientes. En Santeño, los 182 registraron al menos uno.\nLos recuentos describen las fichas disponibles. La formación de dientes no determina por sí sola la calidad comercial.")
        ax=fig.add_axes([.23,.20,.70,.50]);eje(ax)
        base=np.zeros(6)
        for col,label,color in zip(["sin_dientes","un_diente","dos_o_mas"],["Sin dientes","Un diente","Dos o más"],[GOLD,"#aecbdb",GREEN]):
            ax.barh(y,z[col],left=base,height=.55,label=label,color=color)
            for i,v in enumerate(z[col]):
                if v>=12:
                    ax.text(base[i]+v/2,i,str(v),ha="center",va="center",weight="bold",color="white" if color==GREEN else NAVY)
            base+=z[col]
        for i,v in enumerate(base):
            ax.text(v+4,i,f"n = {int(v)}",va="center",weight="bold")
        ax.set(xlim=(0,233),xlabel="Fichas individuales")
        ax.legend(ncol=3,loc="lower left",bbox_to_anchor=(0,1.03),frameon=False)
        guardar(fig,"03_dientes")

        fig=pagina(4,"Del conteo inicial a las fichas asignadas","La diferencia entre los totales es de 96 registros. Su causa solo se conoce en parte.",
                   "De 810 bulbos iniciales, 29 seleccionados para exposición quedaron sin parcela. Persiste una diferencia neta de 67.\nLa comparación no mide pérdidas en almacenamiento ni permite estimar mortalidad. Los pesos de lote se conservan.")
        ax=fig.add_axes([.23,.20,.68,.50]);eje(ax)
        ax.hlines(y,z.fichas,z.original,color="#9ab4bc",lw=3)
        ax.scatter(z.original,y,s=85,facecolors="white",edgecolor=NAVY,label="Conteo inicial",zorder=3)
        ax.scatter(z.fichas,y,s=60,color=GREEN,label="Fichas asignadas",zorder=4)
        for i,row in enumerate(z.itertuples()):
            ax.text(row.fichas-5,i,str(row.fichas),ha="right",va="center",color=GREEN,weight="bold")
            ax.text(row.original+5,i,str(row.original),va="center")
        ax.set(xlim=(0,235),xlabel="Bulbos por cultivar")
        ax.legend(ncol=2,loc="lower left",bbox_to_anchor=(0,1.03),frameon=False)
        guardar(fig,"04_conteos")


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    FIG.mkdir(exist_ok=True,parents=True)
    datos=tablas(*procesar(*leer()).values())
    z=datos["Balance"]
    exigir(z.fichas.sum()==714 and z.peso_lote_g.sum()==13630 and z.productivas.sum()==22,"Balance")
    for nombre,d in datos.items():
        d.to_csv(OUT/(nombre.lower()+".csv"),index=False,float_format="%.10g",date_format="%Y-%m-%d")
    excel(datos)
    figuras(datos)
    print(z.to_string(index=False))


if __name__=="__main__":
    main()
