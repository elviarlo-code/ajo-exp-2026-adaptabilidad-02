"""DBCA balanceado de Vista Florida. Rendimiento total acumulado en t/ha."""
from itertools import combinations
from pathlib import Path
import os
import tempfile
import numpy as np
import pandas as pd
from scipy import stats
from ensayo import ROOT, leer, procesar, exigir

os.environ.setdefault("MPLCONFIGDIR", tempfile.mkdtemp())
os.environ.setdefault("XDG_CACHE_HOME", os.environ["MPLCONFIGDIR"])
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

OUT = ROOT / "results/fase4"
FIG = ROOT / "figures/fase4"
N, SEED = 99999, 2026


def permutar(y):
    # En bloques completos SC total y SC de bloques son invariantes.
    # F crece con la suma de cuadrados de los totales de tratamiento.
    # Usar medias unidades de gramo para conservar empates exactos.
    g = np.rint(y * 1200).astype("int64")
    exigir(np.allclose(g / 1200,y), "Revisar precisión de pesos")
    obs = (g.sum(axis=0)**2).sum()
    rng = np.random.default_rng(SEED)
    extremos = 0
    for inicio in range(0,N,5000):
        lote = np.broadcast_to(g,(min(5000,N-inicio),*g.shape))
        sim = rng.permuted(lote,axis=2)
        extremos += np.count_nonzero((sim.sum(axis=1)**2).sum(axis=1)>=obs)
    return extremos, (extremos+1)/(N+1)


def analizar(u):
    u = u.sort_values(["bloque","tratamiento"]).reset_index(drop=True)
    nombres = u.cultivar.unique()
    cod = u.tratamiento.unique()
    y = u.rendimiento_t_ha.to_numpy().reshape(4,6)
    exigir(np.allclose(y.ravel(),u.peso_total_bulbos_g/600), "Error de conversión")
    m, mb, mu = y.mean(0), y.mean(1), y.mean()
    ajuste = m + mb[:,None] - mu
    resid = y-ajuste
    sc = np.array([4*((m-mu)**2).sum(),6*((mb-mu)**2).sum(),
                   (resid**2).sum(), ((y-mu)**2).sum()])
    gl = np.array([5,3,15,23])
    cm = sc/gl
    cm[-1] = np.nan
    mse = cm[2]
    f = cm[:2]/mse
    anova = pd.DataFrame(dict(fuente=["Cultivar","Bloque","Error","Total"],gl=gl,SC=sc,CM=cm,
                              F=np.r_[f,np.nan,np.nan],p=np.r_[stats.f.sf(f,gl[:2],15),np.nan,np.nan]))
    ee = np.sqrt(mse/4)
    ancho = stats.t.ppf(.975,15)*ee
    medias = pd.DataFrame(dict(codigo=cod,cultivar=nombres,media=m,EE=ee,
                               IC95_inf=m-ancho,IC95_sup=m+ancho,DE_residual=resid.std(0,ddof=1)))
    # Comparaciones positivas en el sentido mayor media observada menos menor.
    margen = stats.studentized_range.ppf(.95,6,15)*ee
    pares = []
    for i,j in combinations(np.argsort(-m),2):
        d = m[i]-m[j]
        p = stats.studentized_range.sf(d/ee,6,15)
        pares.append([cod[i],cod[j],d,d-margen,d+margen,p,p<.05])
    tuk = pd.DataFrame(pares,columns=["A","B","A_menos_B","ICsim_inf","ICsim_sup","p_Tukey","significativo"])
    parcelas = u[["codigo_parcela","bloque","tratamiento","peso_total_bulbos_g","rendimiento_t_ha"]].copy()
    parcelas["ajuste"] = ajuste.ravel()
    parcelas["residuo"] = resid.ravel()
    # En el diseño balanceado todos los elementos diagonales de H son 9/24.
    h = 9/24
    parcelas["residuo_est"] = parcelas.residuo/np.sqrt(mse*(1-h))
    parcelas["Cook"] = parcelas.residuo_est**2*h/(9*(1-h))
    sens = medias[["codigo","cultivar","media"]].copy()
    for k in range(4):
        sens[f"sin_B{k+1}"] = np.delete(y,k,axis=0).mean(0)
    extremos,pperm = permutar(y)
    sh = stats.shapiro(resid.ravel())
    bf = stats.levene(*resid.T,center="median")
    diag = pd.DataFrame([
        ("Media general t/ha",mu),("CV residual (%)",100*np.sqrt(mse)/mu),
        ("Eta cuadrado parcial de cultivar",sc[0]/(sc[0]+sc[2])),
        ("Shapiro W",sh.statistic),("Shapiro p orientativo",sh.pvalue),
        ("Brown-Forsythe F",bf.statistic),("Brown-Forsythe p orientativo",bf.pvalue),
        ("Umbral exploratorio Cook",4/24),("Tukey diferencia crítica t/ha",margen),
        ("Semilla",SEED),("Permutaciones",N),("Simulaciones F ≥ observado",extremos),
        ("p Monte Carlo condicional",pperm)],columns=["Indicador","Valor"])
    return {"ANOVA":anova,"Medias":medias,"Tukey":tuk,"Parcelas":parcelas,
            "Sensibilidad":sens,"Diagnóstico":diag}


NOTAS = [
    ("Respuesta","Peso inicial de ambas cosechas en gramos por parcela de 6 m², dividido entre 600. Rendimiento total en t/ha, incluidos descartes. Ceros de 101 y 201 conservados."),
    ("Diseño","24 parcelas, seis cultivares y cuatro bloques fijos. Modelo aditivo. Una observación por celda impide separar interacción y error."),
    ("ANOVA","Contraste global de igualdad de medias con efecto de bloque. El plan se definió después de los descriptivos. Inferencia condicionada al modelo y al ensayo de Vista Florida 2026."),
    ("Medias","IC individuales del 95 % para medias ajustadas. El balance hace que coincidan con las medias aritméticas. DE residual describe los cuatro residuos de cada cultivar."),
    ("Tukey","15 contrastes bilaterales A menos B, IC simultáneos del 95 % y p ajustados con el rango studentizado y 15 gl residuales. Una diferencia no significativa no acredita equivalencia."),
    ("Aleatorización","El DBCA está documentado, pero falta el detalle del sorteo. Prueba complementaria bajo la hipótesis nula estricta, suponiendo asignación libre e independiente dentro de cada bloque."),
    ("Monte Carlo","Se permutan etiquetas dentro del bloque. p = (1 + simulaciones con F al menos tan grande como la observada) / (1 + simulaciones). El mínimo posible es 0,00001."),
    ("Diagnóstico","Shapiro–Wilk y Brown–Forsythe sobre residuos son orientativos por dependencia y n pequeño. Tukey supone varianza común. Revisar gráficos y distancia de Cook. No se excluyeron parcelas."),
    ("Sensibilidad","Medias recalculadas sin un bloque cada vez. La estabilidad del orden en estas cuatro variantes no permite extrapolar a otros ambientes."),
    ("Cobertura","Los 714 registros individuales no intervienen en el modelo. Se conserva el peso de lote completo, incluidos los 29 bulbos de exposición. La diferencia neta de 67 registros limita los análisis basados en conteos.")
]


def exportar(tablas):
    with pd.ExcelWriter(OUT/"Productividad_2026.xlsx",engine="xlsxwriter") as writer:
        num=writer.book.add_format({"num_format":"0.0000"})
        prob=writer.book.add_format({"num_format":"0.00000000"})
        txt=writer.book.add_format({"text_wrap":True,"valign":"vcenter"})
        for nombre,d in {"Guía":pd.DataFrame(NOTAS,columns=["Fase 4","Interpretación"]),**tablas}.items():
            if nombre!="Guía":
                d.to_csv(OUT/(nombre.lower()+".csv"),index=False,float_format="%.12g")
            d.to_excel(writer,sheet_name=nombre,index=False)
            s=writer.sheets[nombre]
            s.add_table(0,0,len(d),len(d.columns)-1,{"columns":[{"header":c} for c in d],"style":"Table Style Medium 4"})
            s.freeze_panes(1,1)
            s.set_landscape()
            s.fit_to_pages(1,1)
            for j,c in enumerate(d):
                ancho=max(17,len(c)+5)
                if d[c].dtype==object:
                    ancho=max(ancho,min(44,d[c].str.len().max()+4))
                fmt=prob if c in ["p","p_Tukey","Valor"] else num if d[c].dtype.kind=="f" else None
                s.set_column(j,j,ancho,fmt)
            if nombre=="Guía":
                s.set_column(0,0,24,txt)
                s.set_column(1,1,94,txt)
                for i in range(1,len(d)+1):
                    s.set_row(i,56)


def informe(tablas):
    an,m,p,x,s,d=tablas.values()
    teal,ink,amber="#00776b","#17334a","#ae5813"
    plt.rcParams.update({"font.size":11,"text.color":ink,"axes.labelcolor":ink,
                         "axes.spines.top":False,"axes.spines.right":False,
                         "xtick.color":ink,"ytick.color":ink})
    def pagina(i,titulo,bajada,nota):
        fig=plt.figure(figsize=(11.7,8.3))
        fig.text(.055,.935,f"VISTA FLORIDA     /     AJO 2026      •      PRODUCTIVIDAD                                      {i:02}    /    03",color=teal,weight="bold")
        fig.text(.055,.86,titulo,fontsize=21,weight="bold")
        fig.text(.055,.79,bajada,fontsize=12,linespacing=1.45)
        fig.text(.055,.035,nota,fontsize=10,linespacing=1.45)
        return fig

    def guardar(fig,nombre):
        pdf.savefig(fig)
        fig.savefig(FIG/(nombre+".png"),dpi=220)
        plt.close(fig)

    with PdfPages(OUT/"Informe_productividad_2026.pdf",metadata={"CreationDate":None}) as pdf:
        fig=pagina(1,"Blanco INIA y Santeño alcanzaron las mayores medias",
                   "El rendimiento total varió entre cultivares al ajustar por bloque. ANOVA F(5, 15) = 26,97 y p < 0,001.\nLa diferencia entre las dos medias más altas fue 0,380 t/ha. Tukey no la distinguió de cero (p = 0,304).",
                   "Las barras muestran IC individuales del 95 % del modelo. Los puntos claros son las cuatro parcelas por cultivar.\nEl rendimiento incluye descartes y las parcelas 101 y 201 con producción cero. No mide rendimiento comercial.\nEl ensayo cubre una localidad y una campaña. El plan se formuló tras la descripción de los datos.")
        ax=fig.add_axes([.26,.23,.66,.49])
        for i,r in enumerate(m.sort_values("media",ascending=False).itertuples()):
            vals=x.loc[x.tratamiento==r.codigo,"rendimiento_t_ha"]
            ax.scatter(vals,i+np.array([.12,.18,.24,.30]),color="#84adae",s=28)
            ax.errorbar(r.media,i,xerr=r.IC95_sup-r.media,color=teal,fmt="D",capsize=5,lw=2)
            ax.text(2.68,i,f"{r.media:.3f}".replace(".",","),va="center",weight="bold")
        ax.set_yticks(range(6),[f"{r.codigo}   {r.cultivar}" for r in m.sort_values("media",ascending=False).itertuples()])
        ax.set(xlim=(-.05,2.95),ylim=(5.6,-.6),xlabel="Rendimiento total (t/ha)")
        ax.grid(axis="x",alpha=.2)
        guardar(fig,"01_medias")

        fig=pagina(2,"Nueve de las quince diferencias superan el umbral de Tukey",
                   "Cada línea representa un intervalo simultáneo del 95 % para la diferencia A − B en t/ha.\nLos intervalos en verde excluyen el cero. Los demás permiten diferencias en ambas direcciones.",
                   "T1  INIA 105 Donajus       T2  Blanco INIA       T3  Chino       T4  Kyan       T5  Santeño       T6  Cañetano\nDiferencia crítica de Tukey = 0,567 t/ha con 15 grados de libertad del error. Se supone varianza residual común.\nLa falta de significación no establece equivalencia.")
        ax=fig.add_axes([.16,.19,.69,.55])
        ax.axvline(0,color=ink,ls="--",lw=1)
        for i,r in enumerate(p.itertuples()):
            col=teal if r.significativo else "#78889a"
            ax.errorbar(r.A_menos_B,i,xerr=r.ICsim_sup-r.A_menos_B,fmt="o",capsize=3,color=col)
            label="< 0,001" if r.p_Tukey<.001 else f"{r.p_Tukey:.3f}".replace(".",",")
            ax.text(1.025,i,label,va="center",transform=ax.get_yaxis_transform(),color=col)
        ax.text(1.025,1.02,"p ajustado",transform=ax.transAxes,weight="bold")
        ax.set_yticks(range(len(p)),p.A+" − "+p.B)
        ax.set(ylim=(14.7,-.7),xlabel="Diferencia de rendimiento (t/ha)")
        ax.grid(axis="x",alpha=.15)
        guardar(fig,"02_tukey")

        fig=pagina(3,"Dos parcelas de Blanco INIA influyen más en el ajuste",
                   "Las parcelas 102 y 405 superan la referencia de Cook de 4/24. Ambas se conservaron.\nAl omitir cada bloque por turno, Blanco INIA y Santeño mantienen el primer y segundo lugar.",
                   "Shapiro–Wilk p = 0,999 y Brown–Forsythe p = 0,288 son orientativos. Cuatro repeticiones limitan la evaluación de varianzas.\nBajo aleatorización libre por bloque, 0 de 99 999 sorteos igualaron o superaron la F observada (p Monte Carlo = 0,00001).\nEl repositorio describe el DBCA sin detallar el sorteo. La prueba de permutación queda condicionada a ese supuesto.")
        a,b,c,f=fig.subplots(2,2).ravel()
        fig.subplots_adjust(left=.095,right=.94,top=.72,bottom=.19,hspace=.72,wspace=.28)
        a.scatter(x.ajuste,x.residuo,color=teal)
        a.axhline(0,color=ink,lw=.8)
        a.set(xlabel="Ajuste (t/ha)",ylabel="Residuo (t/ha)",title="Residuos del modelo")
        (q,v),(pend,inter,_)=stats.probplot(x.residuo_est)
        b.scatter(q,v,color=teal)
        b.plot(q,inter+pend*q,color=ink,lw=1)
        b.set(xlabel="Cuantil normal",ylabel="Residuo estándar",title="Gráfico cuantil–cuantil")
        c.bar(range(24),x.Cook,color=np.where(x.Cook>4/24,amber,teal))
        c.axhline(4/24,color=ink,ls="--")
        c.set_xticks(range(24),x.codigo_parcela,rotation=90,fontsize=8)
        c.set(title="Influencia por parcela",ylabel="Distancia de Cook")
        for row in s.itertuples():
            f.plot(range(4),row[4:],marker=".",label=row.codigo)
        f.set_xticks(range(4),["Sin B1","Sin B2","Sin B3","Sin B4"])
        f.set(ylabel="Media (t/ha)",title="Sensibilidad por bloque")
        f.legend(loc="center left",bbox_to_anchor=(1,0.5),fontsize=8,frameon=False)
        guardar(fig,"03_diagnosticos")


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    FIG.mkdir(parents=True,exist_ok=True)
    tablas=analizar(procesar(*leer())["ue"])
    exigir(tablas["Tukey"].significativo.sum()==9 and
           np.isclose(tablas["ANOVA"].F.iloc[0],26.966071),"Actualizar interpretación del informe")
    exportar(tablas)
    informe(tablas)
