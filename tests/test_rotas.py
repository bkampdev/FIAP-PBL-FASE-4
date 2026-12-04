import copy
import unittest

from arquivos_auxiliares.rotas import dijkstra


class TestDijkstra(unittest.TestCase):
    def setUp(self):
        self.grafo = {
            "armazenamento": {"controle": 2.0, "habitat": 4.0},
            "controle": {"armazenamento": 2.0, "medico": 3.0},
            "habitat": {"armazenamento": 4.0, "medico": 4.0},
            "medico": {"controle": 3.0, "habitat": 4.0},
            "oxigenio": {},
        }

    def test_menor_rota_e_entrada_preservada(self):
        anterior = copy.deepcopy(self.grafo)
        self.assertEqual(dijkstra(self.grafo, "armazenamento", "medico"),
                         (["armazenamento", "controle", "medico"], 5.0))
        self.assertEqual(self.grafo, anterior)

    def test_recalculo_apos_remocao_em_copia(self):
        cenario = copy.deepcopy(self.grafo)
        del cenario["controle"]["medico"]
        del cenario["medico"]["controle"]
        self.assertEqual(dijkstra(cenario, "armazenamento", "medico"),
                         (["armazenamento", "habitat", "medico"], 8.0))
        self.assertEqual(self.grafo["controle"]["medico"], 3.0)

    def test_mesma_origem_e_destino(self):
        self.assertEqual(dijkstra(self.grafo, "medico", "medico"), (["medico"], 0.0))

    def test_inalcancavel(self):
        self.assertIsNone(dijkstra(self.grafo, "armazenamento", "oxigenio"))

    def test_ids_invalidos(self):
        for origem, destino in [("invalido", "medico"), ("medico", "invalido"), ([], "medico")]:
            with self.subTest(origem=origem, destino=destino), self.assertRaises(ValueError):
                dijkstra(self.grafo, origem, destino)

    def test_pesos_invalidos_inclusive_em_componente_desconectado(self):
        for peso in [-1, float("inf"), float("nan"), "3", True]:
            grafo = copy.deepcopy(self.grafo)
            grafo["oxigenio"]["medico"] = peso
            with self.subTest(peso=peso), self.assertRaises(ValueError):
                dijkstra(grafo, "medico", "medico")

    def test_vizinho_inexistente(self):
        self.grafo["oxigenio"]["ausente"] = 1.0
        with self.assertRaises(ValueError):
            dijkstra(self.grafo, "medico", "medico")

    def test_empate_deterministico_e_peso_zero(self):
        grafo = {"a": {"c": 1, "b": 1}, "b": {"a": 1, "d": 0},
                 "c": {"a": 1, "d": 0}, "d": {"b": 0, "c": 0}}
        self.assertEqual(dijkstra(grafo, "a", "d"), (["a", "b", "d"], 1.0))


if __name__ == "__main__":
    unittest.main()
