import unittest
from importlib import import_module
import numpy as np
from ensayo import leer, procesar

fase=import_module("05_establecimiento")


class Establecimiento(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=fase.analizar(procesar(*leer())["ue"])

    def test_global(self):
        g=self.d["Global"]
        self.assertEqual(g.Total.tolist(),[714,810,596])
        np.testing.assert_allclose(g.p_perm_Holm.iloc[[0,2]],[.00002,.00143])
        np.testing.assert_allclose(fase.holm([.04,.01,.03]),[.06,.03,.06])
        x=self.d["Parcelas"]
        for col,fuente in [("bulbos_asignados","Fichas"),("bulbos_originales","Inicial")]:
            for factor in ["tratamiento","bloque"]:
                error=(x[col]-x["ajuste_logit_"+fuente]).groupby(x[factor]).sum()
                np.testing.assert_allclose(error,0,atol=1e-8)
            self.assertEqual(set(x.loc[x[col]==0,"codigo_parcela"]),{101,201})

    def test_pares(self):
        p=self.d["Pares"]
        self.assertEqual(len(p),30)
        self.assertTrue(((p.p_Tukey<.05)==((p.IC95_inf>0)|(p.IC95_sup<0))).all())
        sig=p.pivot(index=["A","B"],columns="Fuente",values="p_Tukey")<.05
        self.assertEqual(set(sig[sig.Fichas!=sig.Inicial].index),{("T2","T3"),("T3","T5"),("T5","T6")})
        for _,fila in self.d["Sin bloque"].iloc[:,2:].iterrows():
            self.assertEqual(fila.nlargest(2).index.tolist(),["T2","T5"])
