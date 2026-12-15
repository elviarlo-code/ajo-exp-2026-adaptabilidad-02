"""Controles específicos de la campaña de Vista Florida 2026."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FUENTES = {
    "01_Evaluacion_UE_ajo_2026_v6.xlsx": "2f883d54941dcbc9f1216d54a32953f12c8dafc623972a641b4aca1d0c5442c0",
    "02_Bulbos_ajo_2026_estadistica_v2.xlsx": "8e0a95f469f8e55b71513ab2f2d8aaab1c4bb697f161385c4d74b9c24c05cdc2",
}


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def leer():
    libros = []
    for nombre, firma in FUENTES.items():
        datos = (ROOT / "data/raw" / nombre).read_bytes()
        exigir(sha256(datos).hexdigest() == firma, f"Fuente modificada, revisar versión de {nombre}")
        libros.append(BytesIO(datos))
    with pd.ExcelFile(libros[0]) as libro:
        u = libro.parse("UE_2026")
        c = libro.parse("COSECHAS_2026")
    return u, c, pd.read_excel(libros[1], sheet_name="BULBOS_2026")


def vinculo(hijo, padre, clave, campos):
    indice = padre.set_index(clave)
    for campo in campos.split():
        ok = hijo[campo].eq(hijo[clave].map(indice[campo]))
        exigir(ok.all(), f"{campo} incompatible en {hijo.loc[~ok, clave].tolist()}")


def validar(u, c, b):
    for tabla, clave, cantidad in [(u,"ue_id",24), (c,"cosecha_id",48), (b,"id_bulbo",714)]:
        exigir(len(tabla) == cantidad and tabla[clave].nunique() == cantidad, f"Revisar {clave}")
    esperado = {f"B{i}_T{j}" for i in range(1,5) for j in range(1,7)}
    exigir(set(u.ue_id) == esperado and u.ue_id.eq(u.bloque+"_"+u.tratamiento).all(), "DBCA")
    exigir(u.codigo_parcela.nunique() == 24 and u.cultivar.nunique() == 6
           and u.groupby("tratamiento").cultivar.nunique().eq(1).all(), "Parcelas o cultivares")
    exigir(set(c.cosecha_id) == {f"{k}_C{i}" for k in esperado for i in [1,2]}
           and c.cosecha_id.eq(c.ue_id+"_C"+c.numero_cosecha.astype(str)).all(), "Series de cosecha")
    fechas = {1: pd.Timestamp("2026-09-16"), 2: pd.Timestamp("2026-10-15")}
    exigir(u.fecha_siembra.eq(pd.Timestamp("2026-04-17")).all()
           and c.fecha_cosecha.eq(c.numero_cosecha.map(fechas)).all(), "Fechas")
    vinculo(c,u,"ue_id","codigo_parcela bloque tratamiento cultivar")
    vinculo(b,c,"cosecha_id","ue_id codigo_parcela tratamiento cultivar fecha_cosecha")
    exigir(u.n_dientes_sembrados.eq(100).all() and u.area_util_m2.eq(6).all(), "Siembra o área")
    for col in ["diametro_ecuatorial_mm","diametro_polar_mm","peso_bulbo_g"]:
        exigir((np.isfinite(b[col]) & b[col].gt(0)).all(), col)
    exigir((b.n_dientes.ge(0) & b.n_dientes.mod(1).eq(0)).all()
           and b.n_dientes.eq(pd.to_numeric(b.dientes_ficha.replace("-", "0"))).all()
           and b.diferenciacion.eq(np.where(b.n_dientes.gt(0),"Sí","No")).all(), "Dientes")
    exigir(b.n_dientes.gt(0).sum() == 596 and b.marca_x.dropna().eq("X").all(), "Diferenciación o X")
    repetidas = b[b.duplicated(["cosecha_id","numero_ficha"], keep=False)]
    exigir(set(repetidas.id_bulbo) == {"F06-0197","F06-0198"}
           and repetidas.peso_bulbo_g.nunique() == 2, "Revisar números de ficha repetidos")
    n = c.cosecha_id.map(b.cosecha_id.value_counts()).fillna(0)
    exigir(n.eq(c.n_bulbos_cosecha).all() and n.eq(c.n_fichas_asignadas).all(), "Conteos por cosecha")
    exigir(c.n_bulbos_original.between(0,100).all() and c.n_bulbos_original.sum() == 810
           and (n-c.n_bulbos_original).eq(c.cambio_conteo).all(), "Conteos iniciales")
    peso = c.peso_total_bulbos_g
    exigir(peso.ge(0).all() and peso.sum() == 13630 and peso.eq(0).eq(n.eq(0)).all(), "Pesos de lote")
    grupos = c.groupby("ue_id")
    for destino, fuente in [("bulbos_asignados","n_bulbos_cosecha"),
                            ("bulbos_originales","n_bulbos_original"),
                            ("peso_total_bulbos_g","peso_total_bulbos_g")]:
        exigir(u[destino].eq(u.ue_id.map(grupos[fuente].sum())).all(), destino)
    exigir(set(u.loc[u.bulbos_asignados.eq(0),"codigo_parcela"]) == {101,201}
           and u.bulbos_asignados.le(u.n_dientes_sembrados).all(), "Revisar ceros y límites")


def procesar(u, c, b):
    validar(u,c,b)
    b = b.copy()
    b["bloque"] = b.ue_id.map(u.set_index("ue_id").bloque)
    b["indice_forma"] = b.diametro_polar_mm / b.diametro_ecuatorial_mm
    b["con_dientes"] = b.n_dientes.gt(0).astype(int)
    b["varios_dientes"] = b.n_dientes.ge(2).astype(int)
    b["x_registrada"] = b.marca_x.eq("X").astype(int)
    b["numero_repetido"] = b.duplicated(["cosecha_id","numero_ficha"],keep=False).astype(int)
    c = c.copy()
    c["peso_fichas_30d_g"] = c.cosecha_id.map(b.groupby("cosecha_id").peso_bulbo_g.sum()).round(2)
    c["diferencia_peso_g"] = (c.peso_fichas_30d_g-c.peso_total_bulbos_g).round(2)
    u = u.drop(columns=["peso_anotado_g","plantas_con_ficha","sin_ficha_pct","peso_medio_fichas_g",
                        "peso_fichas_30d_g","fichas_por_diente_pct"])
    grupos = b.groupby("ue_id")
    for col in ["con_dientes","varios_dientes","x_registrada"]:
        u["n_"+col] = u.ue_id.map(grupos[col].sum()).fillna(0).astype(int)
    u["n_sin_dientes"] = u.bulbos_asignados-u.n_con_dientes
    u["peso_fichas_30d_g"] = u.ue_id.map(grupos.peso_bulbo_g.sum())
    for col in ["peso_bulbo_g","diametro_ecuatorial_mm","diametro_polar_mm","n_dientes","indice_forma"]:
        u["media_"+col] = u.ue_id.map(grupos[col].mean())
    u["fichas_por_100"] = 100*u.bulbos_asignados/u.n_dientes_sembrados
    u["con_dientes_por_100"] = 100*u.n_con_dientes/u.n_dientes_sembrados
    u["sin_dientes_pct"] = 100*u.n_sin_dientes/u.bulbos_asignados.replace(0,np.nan)
    u["rendimiento_kg_m2"] = u.peso_total_bulbos_g/1000/u.area_util_m2
    u["rendimiento_t_ha"] = 10*u.rendimiento_kg_m2
    return {"ue":u, "cosechas":c, "bulbos":b}


def ejecutar(exportar=False):
    tablas = procesar(*leer())
    u,c,b = tablas.values()
    informe = [
        "# Ajo 2026 · Auditoría de datos",
        "## Controles superados con advertencias",
        f"DBCA completo de {len(u)} parcelas, {len(c)} cosechas y {len(b)} fichas únicas. "
        "Se verificaron identificadores, relaciones, fechas, conteos, pesos, diámetros positivos y codificación de dientes.",
        f"Se sembraron {u.n_dientes_sembrados.sum()} dientes en {u.area_util_m2.sum()} m². "
        f"Los lotes suman {u.peso_total_bulbos_g.sum():g} g. Las parcelas 101 y 201 permanecen en el análisis.",
        f"{b.con_dientes.sum()} fichas con dientes, {u.n_sin_dientes.sum()} sin dientes y "
        f"{b.varios_dientes.sum()} con dos o más. Hay {b.x_registrada.sum()} marcas X. "
        "La ausencia de marca no acredita calidad comercial.",
        "## Límites de interpretación",
        f"El conteo inicial fue de {c.n_bulbos_original.sum()} bulbos. "
        f"Los conteos actualizados difieren en {c.cambio_conteo.ne(0).sum()} lotes y coinciden con las fichas por cosecha. "
        "Los 29 de exposición sin parcela quedan fuera del archivo individual. "
        "La diferencia neta adicional de 67 sigue sin explicación. El 29,75 % mide fichas por siembra, no supervivencia.",
        "Se conservan ambos números 09 de 205 C2 con distintos identificadores y pesos. "
        "Se mantienen las correcciones de 405 C1 y 406 C2. Las notas manuscritas pendientes siguen en bulbos_2026.csv.",
        f"Las mediciones individuales a los 30 días suman {b.peso_bulbo_g.sum():.2f} g. "
        "La cobertura y el momento difieren del pesaje de lote. No estimar pérdida de humedad por resta.",
        "## Lotes para cotejo",
        "Se muestran cambios de conteo, aumentos de peso o diferencias absolutas de al menos 50 % "
        "del peso inicial. El umbral es una alerta descriptiva. No se eliminan filas.",
    ]
    filas = ["| Parcela | Cosecha | Inicial | Fichas | Lote g | Fichas g |",
             "|---:|---:|---:|---:|---:|---:|"]
    for x in c.itertuples():
        if x.cambio_conteo or x.diferencia_peso_g > 0 or abs(x.diferencia_peso_g) >= .5*x.peso_total_bulbos_g > 0:
            filas.append(f"| {x.codigo_parcela} | {x.numero_cosecha} | {x.n_bulbos_original} | "
                         f"{x.n_fichas_asignadas} | {x.peso_total_bulbos_g:.2f} | {x.peso_fichas_30d_g:.2f} |")
    informe.extend(["\n".join(filas), "## Fuentes verificadas por SHA-256 · commit 497e50a"])
    informe.extend(f"- `{k}` — `{v}`" for k,v in FUENTES.items())
    destino = ROOT / "results"
    destino.mkdir(exist_ok=True)
    (destino/"auditoria_2026.md").write_text("\n\n".join(informe)+"\n",encoding="utf-8")
    if exportar:
        carpeta = ROOT/"data/processed"
        carpeta.mkdir(parents=True,exist_ok=True)
        for nombre, tabla in tablas.items():
            tabla.to_csv(carpeta/f"{nombre}_2026.csv",index=False, date_format="%Y-%m-%d",
                         float_format="%.10g",lineterminator="\n")
            print(nombre,len(tabla))
    print(informe[1])
