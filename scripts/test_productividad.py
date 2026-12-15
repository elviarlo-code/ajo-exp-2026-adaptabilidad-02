import unittest
from importlib import import_module
import numpy as np
import pandas as pd
from ensayo import leer, procesar

fase = import_module("04_productividad")


class Productividad(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = fase.analizar(procesar(*leer())["ue"])

    def test_modelo_independiente(self):
        x = self.d["Parcelas"]
        y = x.peso_total_bulbos_g.to_numpy()/600
        a = self.d["ANOVA"]
        def error(cols):
            z = pd.get_dummies(x[cols],drop_first=True,dtype=float)
            X = np.column_stack([np.ones(len(x)),z])
            return y-X@np.linalg.lstsq(X,y,rcond=None)[0]
        r = error(["bloque","tratamiento"])
        np.testing.assert_allclose(r,x.residuo,atol=1e-12)
        for i,col in enumerate(["bloque","tratamiento"]):
            e = error([col])
            self.assertAlmostEqual((e@e-r@r)/a.gl[i]/(r@r/15),a.F[i])
        self.assertAlmostEqual(a.SC[:3].sum(),a.SC[3])
        self.assertEqual(set(x.loc[x.rendimiento_t_ha==0,"codigo_parcela"]),{101,201})

    def test_contrastes(self):
        p = self.d["Tukey"]
        self.assertEqual(len({frozenset(pair) for pair in zip(p.A,p.B)}),15)
        self.assertTrue((p.ICsim_inf.gt(0)==p.p_Tukey.lt(.05)).all())
        self.assertAlmostEqual(p.p_Tukey.iloc[0],.304138,places=5)
        self.assertAlmostEqual(self.d["Diagnóstico"].Valor.iloc[-1],.00001)
        for col in self.d["Sensibilidad"].columns[3:]:
            self.assertEqual(list(self.d["Sensibilidad"].nlargest(2,col).codigo),["T2","T5"])
