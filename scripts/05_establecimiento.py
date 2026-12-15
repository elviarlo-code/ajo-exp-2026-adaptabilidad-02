"""Fase 5. Contrastes de conteos documentados por 100 dientes sembrados."""
from importlib import import_module
from itertools import combinations
import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import expit, xlogy
from ensayo import ROOT, leer, procesar, exigir

dbca = import_module("04_productividad")
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

OUT = ROOT / "results/fase5"
FIG = ROOT / "figures/fase5"
FUENTES = {"Fichas":"bulbos_asignados","Inicial":"bulbos_originales",
           "Con dientes":"n_con_dientes"}


def holm(p):
    p = np.asarray(p)
    orden = np.argsort(p)
    ajustado = np.maximum.accumulate(p[orden]*np.arange(len(p),0,-1))
    return np.minimum(1,ajustado[np.argsort(orden)])


def logit(X,y):
    # IRLS con 24 observaciones agrupadas de tamaño 100.
    beta = np.zeros(X.shape[1])
    for paso in range(100):
        prob = expit(X@beta)
        peso = 100*prob*(1-prob)
        exigir(peso.min()>1e-9,"Comprobar separación del modelo")
        cambio = np.linalg.solve((X.T*peso)@X, X.T@(y-100*prob))
        beta += cambio
        if np.max(np.abs(cambio))<1e-10:
            break
    else:
        raise ValueError("El modelo no converge")
    mu = 100*expit(X@beta)
    dev = 2*(xlogy(y,y/mu)+xlogy(100-y,(100-y)/(100-mu))).sum()
    phi = np.sum((y-mu)**2/(mu*(1-mu/100)))/(len(y)-X.shape[1])
    return mu,dev,phi


def analizar(u, incluir_dientes=False):
    u = u.sort_values(["bloque","tratamiento"]).reset_index(drop=True)
    exigir(len(u)==24 and u.n_dientes_sembrados.eq(100).all(),"Revisar diseño y denominadores")
    a = u[["ue_id","codigo_parcela","bloque","tratamiento","cultivar","n_dientes_sembrados",
           *FUENTES.values()]].copy()
    a["cambio"] = a.bulbos_asignados-a.bulbos_originales
    nombres = u.cultivar.unique()
    cod = u.tratamiento.unique()
    X = np.column_stack([np.ones(24),pd.get_dummies(u[["bloque","tratamiento"]],drop_first=True,dtype=float)])
    globales,medias,pares,quasi,sens = [],[],[],[],[]
    q = stats.studentized_range.ppf(.95,6,15)
    for nombre,col in FUENTES.items():
        y = u[col].to_numpy(dtype=float).reshape(4,6)
        m = y.mean(0)
        res = y-m-y.mean(1)[:,None]+y.mean()
        mse = (res**2).sum()/15
        f = 4*((m-y.mean())**2).sum()/5/mse
        k,p = dbca.permutar(y)
        globales.append([nombre,y.sum(),y.mean(),f,stats.f.sf(f,5,15),k,p])
        if nombre=="Con dientes" and not incluir_dientes:
            continue
        a["residuo_"+nombre] = res.ravel()
        ee = np.sqrt(mse/4)
        ancho = stats.t.ppf(.975,15)*ee
        for i in range(6):
            medias.append([nombre,cod[i],nombres[i],y[:,i].sum(),m[i],ee,m[i]-ancho,m[i]+ancho])
        for i,j in combinations(range(6),2):
            d = m[i]-m[j]
            pares.append([nombre,cod[i],cod[j],d,d-q*ee,d+q*ee,stats.studentized_range.sf(abs(d)/ee,6,15)])
        for j in range(4):
            sens.append([nombre,f"B{j+1}",*np.delete(y,j,axis=0).mean(0)])
        mu,dev,phi = logit(X,y.ravel())
        _,dev0,_ = logit(X[:,:4],y.ravel())
        f_q = (dev0-dev)/5/phi
        quasi.append([nombre,dev0,dev,phi,f_q,stats.f.sf(f_q,5,15)])
        a["ajuste_logit_"+nombre] = mu
    g = pd.DataFrame(globales,columns=["Fuente","Total","Por_100","F_5_15","p_modelo","extremos","p_perm"])
    for col in ["p_modelo","p_perm"]:
        g.loc[[0,2],col+"_Holm"] = holm(g.loc[[0,2],col])
    m = pd.DataFrame(medias,columns=["Fuente","T","Cultivar","Total","Por_100","EE","IC95_inf","IC95_sup"])
    cambio = m.iloc[:6][["T","Cultivar","Por_100"]].rename(columns={"Por_100":"Fichas"})
    cambio["Inicial"] = m.Por_100.to_numpy()[6:12]
    cambio["Cambio_pp"] = cambio.Fichas-cambio.Inicial
    for col in ["Fichas","Inicial"]:
        cambio["Orden_"+col] = cambio[col].rank(ascending=False).astype(int)
    return {"Comparación":cambio,"Global":g,"Medias":m,
            "Pares":pd.DataFrame(pares,columns=["Fuente","A","B","A_menos_B_pp","IC95_inf","IC95_sup","p_Tukey"]),
            "Cuasibinomial":pd.DataFrame(quasi,columns=["Fuente","Dev_bloques","Dev_completo","Dispersion","F_aprox","p_aprox"]),
            "Parcelas":a,"Sin bloque":pd.DataFrame(sens,columns=["Fuente","Omitido",*cod])}

NOTAS = [
    ("Objetivo","Comparar bulbos documentados por 100 dientes sembrados. Las 24 parcelas incluyen 101 y 201 con cero. Cada cultivar suma 400 dientes en cuatro bloques."),
    ("Fichas","Respuesta prioritaria. 714 fichas con parcela y cosecha verificables. Se excluyen 29 de exposición sin parcela. Queda un saldo neto adicional de 67 respecto a 810."),
    ("Inicial","Sensibilidad con los conteos completos originales, sin reincorporar filas de exposición. Son dos mediciones del mismo ensayo. No se consideran réplicas independientes."),
    ("Interpretación","El 29,75 % mide documentación por siembra. El 33,75 % inicial es otra estimación sujeta a errores. La selección por calidad podría sesgar las tasas. Ninguna permite identificar la mortalidad exacta."),
    ("Global","Modelo lineal aditivo con bloques fijos y 15 gl de error. Holm se aplica conjuntamente a fichas y fichas con al menos un diente por 100 sembrados, según el plan. Inicial queda fuera de esa familia."),
    ("Permutación","99 999 sorteos, semilla 2026. p = (extremos + 1) / 100 000. Se supone asignación libre dentro de cada bloque. El sorteo no está documentado en detalle. Holm se aplica por separado a los p de permutación."),
    ("Medias","Medias ajustadas por bloque en puntos por 100, con intervalos individuales del 95 % del modelo lineal. No incorporan incertidumbre de registro."),
    ("Pares","Exploratorio. Para cada fuente, 15 diferencias A menos B en puntos porcentuales. Tukey al 95 % con error común del DBCA. Interpretar con cautela por la heterogeneidad y los cuatro bloques."),
    ("Cuasibinomial","Logit agrupado, denominador 100. Dispersión de Pearson con 15 gl. F aproximada = reducción de desviancia / (5 × dispersión). Ajustes por parcela expresados por 100."),
    ("Sin bloque","Medias de tres bloques, omitiendo el indicado. Análisis descriptivo de influencia. El orden observado no demuestra superioridad ni estabilidad en otros ambientes."),
    ("Códigos","T1 Donajus, T2 Blanco INIA, T3 Chino, T4 Kyan, T5 Santeño y T6 Cañetano. El plan se formuló después de los descriptivos.")
]


def exportar(datos):
    with pd.ExcelWriter(OUT/"Establecimiento_2026.xlsx",engine="xlsxwriter") as writer:
        libro=writer.book
        texto=libro.add_format({"text_wrap":True,"valign":"vcenter"})
        decimal=libro.add_format({"num_format":"0.0000"})
        prob=libro.add_format({"num_format":"0.00000000"})
        for nombre,d in {"Guía":pd.DataFrame(NOTAS,columns=["Fase 5","Criterios de lectura"]),**datos}.items():
            if nombre!="Guía":
                d.to_csv(OUT/(nombre.lower().replace(" ","_")+".csv"),index=False,float_format="%.12g")
            d.to_excel(writer,sheet_name=nombre,index=False)
            s=writer.sheets[nombre]
            s.add_table(0,0,len(d),len(d.columns)-1,{"columns":[{"header":c} for c in d],"style":"Table Style Medium 4"})
            s.freeze_panes(1,1)
            s.set_landscape()
            s.fit_to_pages(1,1)
            for j,c in enumerate(d):
                fmt=prob if c.startswith("p_") else decimal if d[c].dtype.kind=="f" else None
                s.set_column(j,j,max(len(c)+5,23 if d[c].dtype==object else 17),fmt)
            if nombre=="Guía":
                s.set_column(0,0,24,texto)
                s.set_column(1,1,98,texto)
                for i in range(1,len(d)+1):
                    s.set_row(i,54)


def informe(datos):
    comp,g,m,p,q,a,s=datos.values()
    verde,azul,naranja="#007868","#18354e","#aa5515"
    plt.rcParams.update({"font.size":11,"text.color":azul,"axes.labelcolor":azul,
                         "axes.spines.right":False,"axes.spines.top":False,"axes.spines.left":False})
    def pagina(i,titulo,sub,nota):
        fig=plt.figure(figsize=(11.7,8.3))
        fig.text(.055,.934,f"VISTA FLORIDA    /    AJO 2026      •      ESTABLECIMIENTO DOCUMENTADO                            0{i}   /   03",color=verde,weight="bold")
        fig.text(.055,.858,titulo,weight="bold",fontsize=20)
        fig.text(.055,.775,sub,fontsize=12,linespacing=1.5)
        fig.text(.055,.035,nota,fontsize=10,linespacing=1.45)
        return fig
    def guardar(fig,name):
        pdf.savefig(fig)
        fig.savefig(FIG/(name+".png"),dpi=220)
        plt.close(fig)
    def decimal(x):
        return f"{x:.2f}".replace(".",",")
    with PdfPages(OUT/"Informe_establecimiento_2026.pdf",metadata={"CreationDate":None}) as pdf:
        fig=pagina(1,"Blanco INIA y Santeño encabezan ambos conteos",
                    "Los cultivares difieren en las fichas por 100 dientes sembrados (F de cultivar = 17,67, 5 y 15 gl, p de Holm < 0,001).\nLos dos primeros mantienen su posición al retirar por turno cualquiera de los cuatro bloques.",
                    "Las fichas cubren 714 de 2 400 dientes sembrados (29,75 %). El conteo inicial fue de 810 (33,75 %).\nLa diferencia de 96 incluye 29 bulbos de exposición sin parcela y un saldo neto de 67 sin explicar.\nEstas tasas describen registros por siembra. La supervivencia exacta y la mortalidad quedan indeterminadas.")
        ax=fig.add_axes([.23,.235,.70,.45])
        z=comp.sort_values("Fichas",ascending=False)
        y=np.arange(6)
        ax.hlines(y,z.Fichas,z.Inicial,color="#9cb7c7",lw=3)
        ax.scatter(z.Inicial,y,facecolor="white",edgecolor=azul,s=65,label="Conteo inicial",zorder=3)
        ax.scatter(z.Fichas,y,color=verde,s=60,label="Fichas asignadas",zorder=4)
        for i,row in enumerate(z.itertuples()):
            ax.text(row.Fichas-1,i,decimal(row.Fichas),ha="right",va="center",color=verde,weight="bold")
            ax.text(row.Inicial+1,i,decimal(row.Inicial),va="center")
        ax.set_yticks(y,z.Cultivar)
        ax.set(xlim=(0,60),ylim=(5.5,-.5),xlabel="Bulbos por 100 dientes sembrados")
        ax.legend(loc="lower left",bbox_to_anchor=(0,1),ncol=2,frameon=False)
        ax.grid(axis="x",alpha=.15)
        guardar(fig,"01_fuentes")

        fig=pagina(2,"La diferencia entre fuentes varía por parcela",
                    "Cada celda muestra fichas asignadas menos conteo inicial. Kyan registra la mayor diferencia media (−7,25).\nLa parcela 305 concentra la mayor diferencia individual, con 21 fichas frente a 37 bulbos iniciales.",
                    "Se sumaron las dos cosechas de cada parcela. Los valores son diferencias de registros, no pérdidas durante el almacenamiento.\nEn 101 y 201 ambos conteos fueron cero por mortalidad total. El cero de otras celdas indica concordancia.")
        ax=fig.add_axes([.24,.225,.68,.47])
        grid=a.pivot(index="tratamiento",columns="bloque",values="cambio")
        ax.imshow(-grid,cmap="YlGnBu",aspect="auto",vmin=0,vmax=16)
        ax.set_yticks(y,comp.Cultivar)
        ax.set_xticks(range(4),grid.columns)
        ax.xaxis.tick_top()
        for i,j in np.ndindex(grid.shape):
            v=grid.iloc[i,j]
            code=a.loc[a.ue_id==f"B{j+1}_T{i+1}","codigo_parcela"].item()
            ax.text(j,i,f"{code}   /   {v:+d}" if v else f"{code}   /   0",ha="center",va="center",color="white" if v<=-9 else azul,weight="bold")
        ax.set_xlabel("Código de parcela   /   diferencia de conteos",labelpad=12)
        guardar(fig,"02_diferencias")

        fig=pagina(3,"Tres comparaciones cambian al usar el conteo inicial",
                    "Diferencias exploratorias A − B en puntos porcentuales. Se aplica Tukey a una familia\nde 15 contrastes por fuente. Se destacan las tres decisiones que cambian y el contraste entre las dos mayores medias.",
                    "T1 Donajus  ·  T2 Blanco INIA  ·  T3 Chino  ·  T4 Kyan  ·  T5 Santeño  ·  T6 Cañetano. Umbral del 5 % por familia.\nLa dispersión de Pearson fue 4,01 en fichas y 5,78 en el conteo inicial. Ambos modelos cuasibinomiales dieron p < 0,01.\nEl DBCA supone efectos aditivos. Las comparaciones dependen de la varianza común y de solo cuatro repeticiones.")
        ax=fig.add_axes([.20,.23,.72,.44])
        ax.axvline(0,color=azul,ls="--",lw=1)
        pairs=[("T2","T5"),("T2","T3"),("T5","T3"),("T5","T6")]
        for i,(l,r) in enumerate(pairs):
            for fuente,offset,color in [("Fichas",-.12,verde),("Inicial",.12,naranja)]:
                v=p[(p.Fuente==fuente)&p.A.isin([l,r])&p.B.isin([l,r])].iloc[0]
                delta=v.A_menos_B_pp*(1 if v.A==l else -1)
                ax.errorbar(delta,i+offset,xerr=v.IC95_sup-v.A_menos_B_pp,fmt="o",color=color,capsize=3,label=fuente if not i else None)
        ax.set_yticks(range(4),[f"{l} − {r}" for l,r in pairs])
        ax.set(ylim=(3.5,-.5),xlabel="Diferencia por 100 sembrados e intervalo simultáneo del 95 %")
        ax.legend(loc="lower left",bbox_to_anchor=(0,1),frameon=False,ncol=2)
        ax.grid(axis="x",alpha=.15)
        guardar(fig,"03_contrastes")


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    FIG.mkdir(parents=True,exist_ok=True)
    datos=analizar(procesar(*leer())["ue"])
    exportar(datos)
    informe(datos)
