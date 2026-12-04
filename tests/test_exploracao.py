import copy
import unittest

from arquivos_auxiliares.exploracao import bfs, dfs, conexoes_criticas


class ExploracaoTest(unittest.TestCase):
    def setUp(self):
        # O triângulo tem alternativas; a ligação para médico é uma ponte.
        self.grafo = {
            'armazenamento': {'controle': 1.0, 'habitat': 2.0},
            'controle': {'armazenamento': 1.0, 'habitat': 1.0},
            'habitat': {'controle': 1.0, 'armazenamento': 2.0, 'medico': 3.0},
            'medico': {'habitat': 3.0, 'oxigenio': 1.0},
            'oxigenio': {'medico': 1.0},
            'laboratorio': {},
        }

    def test_buscas_em_ciclo_sao_deterministicas_e_nao_repetem_nos(self):
        self.assertEqual(bfs(self.grafo, 'armazenamento'),
                         ['armazenamento', 'controle', 'habitat', 'medico', 'oxigenio'])
        self.assertEqual(dfs(self.grafo, 'armazenamento'),
                         ['armazenamento', 'controle', 'habitat', 'medico', 'oxigenio'])
        self.assertEqual(bfs(self.grafo, 'laboratorio'), ['laboratorio'])

    def test_dfs_explora_profundidade_antes_dos_irmaos(self):
        grafo = {'a': {'b': 1, 'c': 1}, 'b': {'a': 1, 'd': 1},
                 'c': {'a': 1}, 'd': {'b': 1}}
        self.assertEqual(bfs(grafo, 'a'), ['a', 'b', 'c', 'd'])
        self.assertEqual(dfs(grafo, 'a'), ['a', 'b', 'd', 'c'])

    def test_criticidade_ignora_redundancia_e_ja_desconectados(self):
        self.assertEqual(conexoes_criticas(self.grafo), [
            ('habitat', 'medico', ['medico', 'oxigenio']),
            ('medico', 'oxigenio', ['oxigenio']),
        ])

    def test_funcoes_nao_alteram_grafo(self):
        original = copy.deepcopy(self.grafo)
        bfs(self.grafo, 'armazenamento')
        dfs(self.grafo, 'armazenamento')
        conexoes_criticas(self.grafo)
        self.assertEqual(self.grafo, original)

    def test_origem_invalida_em_todas_as_funcoes(self):
        for funcao in (bfs, dfs, conexoes_criticas):
            with self.subTest(funcao=funcao.__name__):
                with self.assertRaises(ValueError):
                    funcao(self.grafo, 'inexistente')


if __name__ == '__main__':
    unittest.main()
