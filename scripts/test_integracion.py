from importlib import import_module
import unittest


class Integracion(unittest.TestCase):
    def test_escenarios(self):
        d = import_module("07_integracion").analizar()
        s = d["Síntesis"]
        self.assertEqual(s.total_fichas.sum(),714)
        self.assertEqual(s.C5_mas.sum(),25)
        self.assertEqual(s.C5_sin_X.sum(),19)
        self.assertEqual(len(d["Parcelas"]),24)
        for k in ["puesto_inicial","puesto_fichas"]:
            self.assertEqual(s[k].tolist()[:3],[1,2,3])
        escenarios = d["Sensibilidad"]
        self.assertEqual(len(escenarios),24)
        for _,g in escenarios.groupby("omitido"):
            self.assertEqual(g.tratamiento.tolist()[:2],["T2","T5"])
        t = escenarios.query("omitido=='B4' and tratamiento=='T3'").iloc[0]
        self.assertEqual((t.C5_mas,t.total_fichas),(2,77))
