import unittest
from dataclasses import replace
import numpy as np
from modelo import BASE, CENARIOS, INICIAL, Parametros, derivadas, matriz_proxima_geracao, reproducao, simular

class TestModelo(unittest.TestCase):
    def test_conservacao_analitica(self):
        for p in CENARIOS.values():
            dy = derivadas(0, INICIAL, p)
            self.assertAlmostEqual(sum(dy[:3]), 0, places=13)
            self.assertAlmostEqual(sum(dy[3:6]), 0, places=13)

    def test_conservacao_e_positividade(self):
        for p in CENARIOS.values():
            _, y = simular(p)
            np.testing.assert_allclose(y[:3].sum(axis=0), 1, rtol=0, atol=1e-8)
            np.testing.assert_allclose(y[3:6].sum(axis=0), 1, rtol=0, atol=1e-8)
            self.assertGreaterEqual(y.min(), -1e-8)
            self.assertGreaterEqual(np.diff(y[6]).min(), -1e-8)

    def test_equilibrio_livre(self):
        inicial = (1, 0, 0, 1, 0, 0, 0)
        _, y = simular(BASE, 365, inicial)
        np.testing.assert_allclose(y, np.repeat(np.array(inicial)[:,None],366,axis=1), atol=1e-12)

    def test_rc_matriz(self):
        for p in CENARIOS.values():
            raio = max(abs(np.linalg.eigvals(matriz_proxima_geracao(p))))
            self.assertAlmostEqual(reproducao(p), raio, places=12)

    def test_interrupcao_vias_transmissao(self):
        p = replace(BASE, agua_segura=1)
        self.assertEqual(reproducao(p),0)
        _, y = simular(p,365)
        np.testing.assert_allclose(y[6],0,atol=1e-12)
        self.assertEqual(reproducao(replace(BASE,saneamento=1)),0)

    def test_efeito_controles(self):
        m = {}
        for nome,p in CENARIOS.items():
            _, y = simular(p)
            m[nome] = (y[1,-1]+y[2,-1], y[6,-1])
        self.assertGreater(reproducao(BASE),1)
        self.assertLess(reproducao(CENARIOS["Combinado"]),1)
        self.assertLess(m["Combinado"][0], min(m["Tratamento"][0],m["Água e saneamento"][0]))
        self.assertLess(m["Combinado"][1], min(m["Tratamento"][1],m["Água e saneamento"][1]))

    def test_convergencia(self):
        for p in CENARIOS.values():
            _, a = simular(p)
            _, b = simular(p,rtol=1e-10,atol=1e-12)
            np.testing.assert_allclose(a,b,rtol=0,atol=1e-6)

    def test_entradas_invalidas(self):
        for kwargs in ({"beta_h":-1},{"saneamento":1.1},{"gamma":0},{"sigma_h":float("nan")}):
            with self.assertRaises(ValueError):
                Parametros(**kwargs)
        with self.assertRaises(ValueError):
            simular(inicial=(0.5,0,0,1,0,0,0))
        with self.assertRaises(ValueError):
            simular(dias=0)

if __name__ == "__main__":
    unittest.main()
