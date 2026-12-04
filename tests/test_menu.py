import contextlib
import io
import unittest
from unittest.mock import patch

import codigo_fonte


class MenuTest(unittest.TestCase):
    def executar(self, entradas):
        saida = io.StringIO()
        with patch('builtins.input', side_effect=entradas), contextlib.redirect_stdout(saida):
            codigo_fonte.menu(self.api())
        return saida.getvalue()

    @staticmethod
    def api():
        class API:
            MODULOS = {'armazenamento': {'nome': 'Armazenamento', 'essencial': False},
                       'medico': {'nome': 'Médico', 'essencial': True}}
            ARESTAS = [('armazenamento', 'medico', 2.0)]
            @staticmethod
            def construir_grafo():
                return {'armazenamento': {'medico': 2.0}, 'medico': {'armazenamento': 2.0}}
            @staticmethod
            def matriz_adjacencia(grafo):
                return (['armazenamento', 'medico'], [[0, 2.0], [2.0, 0]])
            @staticmethod
            def bfs(grafo, origem): return [origem, 'medico']
            dfs = bfs
            @staticmethod
            def conexoes_criticas(grafo, origem): return [('armazenamento', 'medico', ['medico'])]
            @staticmethod
            def dijkstra(grafo, origem, destino):
                return None if origem == destino else ([origem, destino], 2.0)
            @staticmethod
            def simular(grafo, modulos, cenario):
                return {'nome': cenario, 'rota_medico': None, 'modulos_sem_acesso': [],
                        'energia_disponivel_kwh': 5, 'demanda_kwh': 6, 'perdas_kwh': 1,
                        'modulos_atendidos': ['medico'], 'modulos_impactados': [], 'alertas': []}
        return API

    def test_rede_consulta_e_entrada_invalida(self):
        texto = self.executar(['x', '1', '2', 'desconhecido', 'medico', '0'])
        for trecho in ['Opção inválida', '2 módulos', '1 conexões', 'Módulo desconhecido', 'Médico']:
            self.assertIn(trecho, texto)

    def test_busca_rota_indisponivel_e_simulacao(self):
        texto = self.executar(['3', 'armazenamento', '4', 'medico', 'medico', '5', 'escassez', '0'])
        for trecho in ['BFS:', 'DFS:', 'medico', 'Rota indisponível', 'escassez', '5 kWh']:
            self.assertIn(trecho, texto)

    def test_saida_por_eof(self):
        self.assertIn('Encerrando', self.executar([]))
