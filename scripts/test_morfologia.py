import unittest
from importlib import import_module
import pandas as pd

m = import_module("06_morfologia")


class TestMorfologia(unittest.TestCase):
    def test_limites(self):
        mm = [24.99,25,35.99,36,45.99,46,55.99,56,65.99,66,75.99,76,85.99,86]
        self.assertEqual(m.clasificar(pd.Series(mm)).tolist(),
                         ["Fuera",*list("334455667788"),"Fuera"])

    def test_conciliacion(self):
        d = m.analizar(*m.procesar(*m.leer()).values())
        a = d["Parcelas"].set_index("codigo_parcela")
        g = d["Calibre por parcela"].groupby("codigo_parcela").sum(numeric_only=True)
        self.assertTrue((g.n.reindex(a.index,fill_value=0)==a.bulbos_asignados).all())
        self.assertTrue((g.peso_g.reindex(a.index,fill_value=0)-a.peso_fichas_30d_g).abs().max()<1e-7)
        self.assertEqual(set(a.index[a.c5_mas_pct.isna()]),{101,201})
        self.assertEqual(a[["c5_mas","c5_sin_x","c5_sin_x_multi"]].sum().tolist(),[25,19,16])
        self.assertEqual(len(d["Pares"]),15)
        self.assertEqual(d["Bulbos"].id_bulbo.nunique(),714)
