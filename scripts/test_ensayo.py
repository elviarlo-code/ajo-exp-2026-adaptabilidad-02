import unittest
from ensayo import leer, procesar, validar


class Ensayo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fuentes = leer()

    def setUp(self):
        self.u, self.c, self.b = (x.copy() for x in self.fuentes)

    def test_agregados(self):
        u,c,b = procesar(self.u,self.c,self.b).values()
        self.assertEqual((len(u),len(c),len(b)),(24,48,714))
        self.assertEqual((u.n_con_dientes.sum(),u.n_sin_dientes.sum(),u.n_varios_dientes.sum()),(596,118,484))
        self.assertEqual(b.numero_repetido.sum(),2)
        self.assertEqual(set(u.loc[u.media_peso_bulbo_g.isna(),"codigo_parcela"]),{101,201})
        self.assertEqual(u.rendimiento_t_ha.eq(0).sum(),2)
        self.assertEqual(u.sin_dientes_pct.isna().sum(),2)
        self.assertAlmostEqual(u.rendimiento_t_ha.mean(),13630/144/100)

    def test_errores(self):
        for tabla,col,valor in [(self.u,"bloque","B5"),(self.c,"n_bulbos_cosecha",99),
                                (self.b,"id_bulbo",self.b.id_bulbo.iloc[1]),
                                (self.b,"cosecha_id","ajena"),(self.b,"peso_bulbo_g",0),
                                (self.b,"n_dientes",-1),(self.c,"peso_total_bulbos_g",None)]:
            with self.subTest(col=col):
                previo = tabla.at[0,col]
                tabla.at[0,col] = valor
                with self.assertRaises(ValueError):
                    validar(self.u,self.c,self.b)
                tabla.at[0,col] = previo
