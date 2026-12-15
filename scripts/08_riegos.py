"""Reconstruir los volúmenes por sesión a partir del caudal y la duración."""
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
u = pd.read_csv(root/'data/processed/ue_2026.csv')
r = pd.read_csv(root/'data/metadata/riegos_parcial_2026.csv')
if len(u) != 24 or not u.fecha_siembra.eq('2026-04-17').all():
    raise ValueError('Revisar la fecha de siembra de las 24 parcelas')
r['dias_desde_siembra'] = (pd.to_datetime(r.fecha)-pd.Timestamp(u.fecha_siembra.iloc[0])).dt.days
r['volumen_m3_por_parcela'] = (r.horas*r.caudal_reportado_L_s*3.6).round(3)
if len(r)!=29 or not r.id.is_unique or r.horas.sum()!=73 or round(r.volumen_m3_por_parcela.sum(),3)!=15.768:
    raise ValueError('Revisar las sesiones y el volumen de riego')
r.to_csv(root/'data/processed/riegos_2026.csv',index=False)
