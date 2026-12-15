import unittest
from importlib import import_module
from ensayo import leer, procesar

fase = import_module("03_descriptivos")


class Descriptivos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = fase.tablas(*procesar(*leer()).values())

    def test_denominadores(self):
        d = self.d["Cultivar"]
        self.assertEqual(d.loc[d.variable=="rendimiento_t_ha","n"].tolist(),[4]*6)
        self.assertEqual(d.loc[d.variable=="media_peso_bulbo_g","n"].tolist(),[3,4,4,3,4,4])
        self.assertEqual(self.d["Parcelas"].peso_c1_pct.isna().sum(),2)

    def test_balance(self):
        z = self.d["Balance"]
        self.assertTrue((z.sin_dientes+z.un_diente+z.dos_o_mas==z.fichas).all())
        self.assertAlmostEqual(z.media_t_ha.mean(),13630/14400)
        self.assertEqual(self.d["Fechas"].peso_lote_g.sum(),13630)
        self.assertEqual(self.d["Dentro_parcela"].groupby("variable").n.sum().tolist(),[714]*5)
