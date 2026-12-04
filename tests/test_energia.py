import math
import unittest

from arquivos_auxiliares.energia import otimizar_perdas


class OtimizarPerdasTests(unittest.TestCase):
    def test_exemplo_manual(self):
        resultado = otimizar_perdas(100, 0.002, 0.003)
        self.assertAlmostEqual(resultado['x_a_kwh'], 60)
        self.assertAlmostEqual(resultado['x_b_kwh'], 40)
        self.assertAlmostEqual(resultado['perda_kwh'], 12)
        self.assertAlmostEqual(resultado['perda_referencia_kwh'], 12.5)

    def test_capacidade_desloca_minimo_e_referencia_para_intervalo_viavel(self):
        resultado = otimizar_perdas(100, 0.002, 0.003, capacidade_a=40)
        self.assertEqual(resultado['x_a_kwh'], 40)
        self.assertEqual(resultado['x_b_kwh'], 60)
        self.assertAlmostEqual(resultado['perda_kwh'], 14)
        self.assertAlmostEqual(resultado['perda_referencia_kwh'], 14)

    def test_minimo_no_extremo_e_coeficientes_nulos(self):
        self.assertEqual(otimizar_perdas(10, 0, 1)['x_a_kwh'], 10)
        self.assertEqual(otimizar_perdas(10, 1, 0)['x_a_kwh'], 0)
        resultado = otimizar_perdas(10, 0, 0, capacidade_a=3)
        self.assertEqual(resultado['x_a_kwh'], 3)
        self.assertEqual(resultado['perda_kwh'], 0)

    def test_demanda_zero(self):
        self.assertEqual(otimizar_perdas(0, 1, 1, 0, 0)['perda_kwh'], 0)

    def test_capacidade_insuficiente(self):
        with self.assertRaisesRegex(ValueError, 'inviável'):
            otimizar_perdas(10, 1, 1, 4, 5)

    def test_dados_invalidos(self):
        for args in [(-1, 1, 1), (1, -1, 1), (1, 1, -1),
                     (1, 1, 1, -1), (1, 1, 1, None, -1),
                     (math.nan, 1, 1), (1, math.inf, 1), (True, 1, 1),
                     ('10', 1, 1)]:
            with self.subTest(args=args), self.assertRaises((ValueError, TypeError)):
                otimizar_perdas(*args)


if __name__ == '__main__':
    unittest.main()
