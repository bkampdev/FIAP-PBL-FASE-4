import copy
import unittest

from arquivos_auxiliares.dados import MODULOS, ARESTAS, construir_grafo, matriz_adjacencia


class DadosTest(unittest.TestCase):
    def test_modulos_e_essenciais(self):
        self.assertEqual(set(MODULOS), {'habitat', 'controle', 'armazenamento', 'agricultura', 'laboratorio', 'comunicacao', 'medico', 'oxigenio'})
        for dados in MODULOS.values():
            self.assertEqual(set(dados), {'nome', 'consumo_kwh', 'prioridade', 'capacidade_kwh', 'comunicacao', 'status', 'essencial'})
            self.assertGreaterEqual(dados['consumo_kwh'], 0)
            self.assertGreaterEqual(dados['capacidade_kwh'], 0)
        for modulo in ('habitat', 'medico', 'oxigenio', 'controle'):
            self.assertTrue(MODULOS[modulo]['essencial'])

    def test_grafo_e_matriz_espelham_arestas_sem_mutar_entrada(self):
        modulos = {'b': {}, 'a': {}, 'c': {}}
        arestas = [('a', 'b', 2.5)]
        antes = copy.deepcopy((modulos, arestas))
        grafo = construir_grafo(modulos, arestas)
        self.assertEqual(grafo, {'a': {'b': 2.5}, 'b': {'a': 2.5}, 'c': {}})
        self.assertEqual(matriz_adjacencia(grafo), (['a', 'b', 'c'], [[0, 2.5, None], [2.5, 0, None], [None, None, 0]]))
        self.assertEqual((modulos, arestas), antes)

    def test_rejeita_arestas_invalidas(self):
        for arestas in ([('a', 'x', 1)], [('a', 'b', -1)], [('a', 'b', float('nan'))], [('a', 'a', 1)], [('a', 'b', 1), ('b', 'a', 2)]):
            with self.subTest(arestas=arestas), self.assertRaises(ValueError):
                construir_grafo({'a': {}, 'b': {}}, arestas)

    def test_topologia_permite_alternativa_e_isolamento(self):
        grafo = construir_grafo()
        self.assertEqual(grafo['armazenamento']['controle'] + grafo['controle']['medico'], 3.0)
        self.assertEqual(grafo['armazenamento']['habitat'] + grafo['habitat']['medico'], 5.0)
        self.assertEqual(set(grafo['laboratorio']), {'agricultura'})
        for origem, destino, distancia in ARESTAS:
            self.assertEqual(grafo[origem][destino], distancia)
            self.assertEqual(grafo[destino][origem], distancia)


if __name__ == '__main__':
    unittest.main()
