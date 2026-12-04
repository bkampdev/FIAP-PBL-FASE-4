"""Testes unitários para simulação de cenários operacionais (#8)."""

import copy
import unittest

from arquivos_auxiliares.cenarios import comparar_cenarios, simular


def _fixture_colonia():
    """Retorna cópias frescas dos módulos e grafo equivalentes à topologia nominal (#2)."""
    modulos = {
        'habitat': {
            'nome': 'Habitação',
            'consumo_kwh': 18.0,
            'prioridade': 1,
            'capacidade_kwh': 5.0,
            'comunicacao': True,
            'status': 'ativo',
            'essencial': True,
        },
        'controle': {
            'nome': 'Controle',
            'consumo_kwh': 8.0,
            'prioridade': 1,
            'capacidade_kwh': 3.0,
            'comunicacao': True,
            'status': 'ativo',
            'essencial': True,
        },
        'armazenamento': {
            'nome': 'Armazenamento de energia',
            'consumo_kwh': 2.0,
            'prioridade': 2,
            'capacidade_kwh': 150.0,
            'comunicacao': True,
            'status': 'ativo',
            'essencial': False,
        },
        'agricultura': {
            'nome': 'Agricultura',
            'consumo_kwh': 12.0,
            'prioridade': 3,
            'capacidade_kwh': 2.0,
            'comunicacao': True,
            'status': 'ativo',
            'essencial': False,
        },
        'laboratorio': {
            'nome': 'Laboratório',
            'consumo_kwh': 10.0,
            'prioridade': 4,
            'capacidade_kwh': 2.0,
            'comunicacao': True,
            'status': 'ativo',
            'essencial': False,
        },
        'comunicacao': {
            'nome': 'Comunicação',
            'consumo_kwh': 6.0,
            'prioridade': 2,
            'capacidade_kwh': 2.0,
            'comunicacao': True,
            'status': 'ativo',
            'essencial': False,
        },
        'medico': {
            'nome': 'Suporte médico',
            'consumo_kwh': 9.0,
            'prioridade': 1,
            'capacidade_kwh': 4.0,
            'comunicacao': True,
            'status': 'ativo',
            'essencial': True,
        },
        'oxigenio': {
            'nome': 'Produção de oxigênio',
            'consumo_kwh': 15.0,
            'prioridade': 1,
            'capacidade_kwh': 4.0,
            'comunicacao': True,
            'status': 'ativo',
            'essencial': True,
        },
    }
    arestas = [
        ('armazenamento', 'controle', 1.0),
        ('controle', 'medico', 2.0),
        ('armazenamento', 'habitat', 2.0),
        ('habitat', 'medico', 3.0),
        ('controle', 'comunicacao', 1.0),
        ('controle', 'oxigenio', 2.0),
        ('habitat', 'agricultura', 2.0),
        ('agricultura', 'laboratorio', 1.0),
    ]
    grafo = {m: {} for m in modulos}
    for u, v, d in arestas:
        grafo[u][v] = float(d)
        grafo[v][u] = float(d)
    return grafo, modulos


CHAVES_CONTRATO = {
    'nome',
    'rota_medico',
    'modulos_sem_acesso',
    'energia_disponivel_kwh',
    'demanda_kwh',
    'perdas_kwh',
    'modulos_atendidos',
    'modulos_impactados',
    'alertas',
}


class TestCenarios(unittest.TestCase):
    def test_cenario_nominal_contrato_e_comparacao_energia(self):
        grafo, modulos = _fixture_colonia()
        res = simular(grafo, modulos, 'nominal')

        self.assertTrue(CHAVES_CONTRATO.issubset(res.keys()))
        self.assertEqual(res['nome'], 'Operação nominal')
        self.assertEqual(res['rota_medico'], (['armazenamento', 'controle', 'medico'], 3.0))
        self.assertEqual(res['modulos_sem_acesso'], [])
        self.assertEqual(res['energia_disponivel_kwh'], 150.0)
        self.assertEqual(res['demanda_kwh'], 80.0)
        # D = 80 kWh, a = 0.002/kWh, b = 0.003/kWh -> x* = 48 / 32 -> L* = 7.68 vs L_ref = 8.0
        self.assertAlmostEqual(res['perdas_kwh'], 7.68, places=6)
        self.assertAlmostEqual(res['perda_otimizada_kwh'], 7.68, places=6)
        self.assertAlmostEqual(res['perda_referencia_kwh'], 8.0, places=6)
        self.assertAlmostEqual(res['economia_perda_kwh'], 0.32, places=6)
        self.assertAlmostEqual(res['eficiencia_referencia_pct'], 90.0, places=4)
        self.assertAlmostEqual(res['eficiencia_otimizada_pct'], 90.4, places=4)
        self.assertEqual(
            res['modulos_atendidos'],
            ['controle', 'habitat', 'medico', 'oxigenio', 'armazenamento', 'comunicacao', 'agricultura', 'laboratorio'],
        )
        self.assertEqual(res['modulos_impactados'], [])
        self.assertEqual(res['alertas'], [])

    def test_cenario_falha_padrao_reroteia_por_redundancia(self):
        grafo, modulos = _fixture_colonia()
        res = simular(grafo, modulos, 'falha')

        self.assertTrue(CHAVES_CONTRATO.issubset(res.keys()))
        self.assertEqual(res['rota_medico'], (['armazenamento', 'habitat', 'medico'], 5.0))
        self.assertEqual(res['modulos_sem_acesso'], [])
        self.assertEqual(res['energia_disponivel_kwh'], 150.0)
        self.assertEqual(res['demanda_kwh'], 80.0)
        # Com rota A indisponível, toda carga passa pela rota B (b = 0.003 -> 0.003 * 80^2 = 19.2 kWh).
        self.assertAlmostEqual(res['perdas_kwh'], 19.2, places=6)
        self.assertAlmostEqual(res['perda_referencia_kwh'], 19.2, places=6)
        self.assertAlmostEqual(res['economia_perda_kwh'], 0.0, places=6)
        self.assertAlmostEqual(res['eficiencia_otimizada_pct'], 76.0, places=4)
        self.assertEqual(len(res['modulos_atendidos']), 8)
        self.assertEqual(res['modulos_impactados'], [])
        self.assertTrue(any('controle-medico' in a and '5 km' in a for a in res['alertas']))
        self.assertFalse(any('ALERTA CRÍTICO' in a for a in res['alertas']))

    def test_cenario_falha_ponte_critica_isola_essencial(self):
        grafo, modulos = _fixture_colonia()
        res = simular(grafo, modulos, {'id': 'falha', 'aresta_removida': ('controle', 'oxigenio')})

        self.assertEqual(res['rota_medico'], (['armazenamento', 'controle', 'medico'], 3.0))
        self.assertEqual(res['modulos_sem_acesso'], ['oxigenio'])
        self.assertIn('oxigenio', res['modulos_impactados'])
        self.assertNotIn('oxigenio', res['modulos_atendidos'])
        self.assertTrue(any('ALERTA CRÍTICO' in a and 'oxigenio' in a for a in res['alertas']))
        # 65 kWh atendidos com ambas rotas A e B ativas: L* = 0.002*39^2 + 0.003*26^2 = 5.07 kWh
        self.assertAlmostEqual(res['perdas_kwh'], 5.07, places=6)
        self.assertAlmostEqual(res['perda_referencia_kwh'], 5.28125, places=6)

    def test_cenario_manutencao_modulo_exclui_incidentes_e_mantem_redundancia(self):
        grafo, modulos = _fixture_colonia()
        res = simular(grafo, modulos, {'id': 'falha', 'modulo_manutencao': 'controle'})

        self.assertEqual(res['rota_medico'], (['armazenamento', 'habitat', 'medico'], 5.0))
        self.assertEqual(res['modulos_sem_acesso'], ['comunicacao', 'controle', 'oxigenio'])
        self.assertEqual(res['modulos_impactados'], ['controle', 'oxigenio', 'comunicacao'])
        self.assertEqual(
            res['modulos_atendidos'],
            ['habitat', 'medico', 'armazenamento', 'agricultura', 'laboratorio'],
        )
        self.assertTrue(any('ALERTA CRÍTICO' in a and 'controle' in a for a in res['alertas']))
        self.assertTrue(any('ALERTA CRÍTICO' in a and 'oxigenio' in a for a in res['alertas']))
        # 51 kWh atendidos apenas pela rota B: 0.003 * 51^2 = 7.803 kWh
        self.assertAlmostEqual(res['perdas_kwh'], 7.803, places=6)

    def test_cenario_falha_sem_rota_para_medico(self):
        grafo, modulos = _fixture_colonia()
        res = simular(
            grafo,
            modulos,
            {'id': 'falha', 'arestas_removidas': [('controle', 'medico'), ('habitat', 'medico')]},
        )
        self.assertIsNone(res['rota_medico'])
        self.assertEqual(res['modulos_sem_acesso'], ['medico'])
        self.assertIsNone(res['perdas_kwh'])
        self.assertNotIn('perda_referencia_kwh', res)
        self.assertTrue(any('ALERTA CRÍTICO' in a and 'medico' in a for a in res['alertas']))

    def test_cenario_escassez_padrao_prioriza_essenciais_e_alerta_falta(self):
        grafo, modulos = _fixture_colonia()
        res = simular(grafo, modulos, 'escassez')

        self.assertTrue(CHAVES_CONTRATO.issubset(res.keys()))
        self.assertEqual(res['rota_medico'], (['armazenamento', 'controle', 'medico'], 3.0))
        self.assertEqual(res['modulos_sem_acesso'], [])
        self.assertEqual(res['energia_disponivel_kwh'], 40.0)
        self.assertEqual(res['demanda_kwh'], 80.0)
        # Essenciais: controle (8) + habitat (18) + medico (9) = 35 kWh atendidos; oxigenio (15) falta!
        self.assertEqual(res['modulos_atendidos'], ['controle', 'habitat', 'medico'])
        self.assertEqual(
            res['modulos_impactados'],
            ['oxigenio', 'armazenamento', 'comunicacao', 'agricultura', 'laboratorio'],
        )
        self.assertTrue(any('ALERTA CRÍTICO' in a and 'oxigenio' in a for a in res['alertas']))
        # Perdas para 35 kWh distribuídos entre A e B: x* = 21 / 14 -> L* = 1.47 vs L_ref = 1.53125
        self.assertAlmostEqual(res['perdas_kwh'], 1.47, places=6)
        self.assertAlmostEqual(res['perda_referencia_kwh'], 1.53125, places=6)
        self.assertAlmostEqual(res['eficiencia_referencia_pct'], 95.625, places=4)
        self.assertAlmostEqual(res['eficiencia_otimizada_pct'], 95.8, places=4)

    def test_cenario_escassez_moderada_cobre_todos_essenciais_sem_alerta_critico(self):
        grafo, modulos = _fixture_colonia()
        res = simular(grafo, modulos, {'id': 'escassez', 'energia_disponivel_kwh': 60.0})

        self.assertEqual(
            res['modulos_atendidos'],
            ['controle', 'habitat', 'medico', 'oxigenio', 'armazenamento', 'comunicacao'],
        )
        self.assertEqual(res['modulos_impactados'], ['agricultura', 'laboratorio'])
        self.assertFalse(any('ALERTA CRÍTICO' in a for a in res['alertas']))
        self.assertTrue(any('Escassez de energia' in a for a in res['alertas']))

    def test_cenario_escassez_severa_alerta_toda_falta_essencial(self):
        grafo, modulos = _fixture_colonia()
        res = simular(grafo, modulos, {'id': 'escassez', 'energia_disponivel_kwh': 20.0})

        # controle (8) cabe -> saldo 12; habitat (18) não cabe; medico (9) cabe -> saldo 3; oxigenio (15) não cabe.
        self.assertEqual(res['modulos_atendidos'], ['controle', 'medico'])
        self.assertIn('habitat', res['modulos_impactados'])
        self.assertIn('oxigenio', res['modulos_impactados'])
        self.assertTrue(any('ALERTA CRÍTICO' in a and 'habitat' in a for a in res['alertas']))
        self.assertTrue(any('ALERTA CRÍTICO' in a and 'oxigenio' in a for a in res['alertas']))
        # Nenhum não essencial deve ser atendido enquanto faltar carga essencial.
        self.assertNotIn('armazenamento', res['modulos_atendidos'])

    def test_cenario_escassez_zero_alerta_todos_essenciais_e_perda_zero(self):
        grafo, modulos = _fixture_colonia()
        res = simular(grafo, modulos, {'id': 'escassez', 'energia_disponivel_kwh': 0.0})

        self.assertEqual(res['modulos_atendidos'], [])
        self.assertEqual(len(res['modulos_impactados']), 8)
        self.assertEqual(res['perdas_kwh'], 0.0)
        for essencial in ('controle', 'habitat', 'medico', 'oxigenio'):
            self.assertTrue(
                any('ALERTA CRÍTICO' in a and essencial in a for a in res['alertas']),
                f'Faltou alerta crítico para {essencial}',
            )

    def test_execucoes_consecutivas_nao_alteram_dados_nominais(self):
        grafo, modulos = _fixture_colonia()
        grafo_original = copy.deepcopy(grafo)
        modulos_original = copy.deepcopy(modulos)

        resultados = comparar_cenarios(grafo, modulos)
        simular(grafo, modulos, {'id': 'falha', 'modulo_manutencao': 'controle'})
        simular(grafo, modulos, {'id': 'falha', 'aresta_removida': ('controle', 'oxigenio')})
        nominal_depois = simular(grafo, modulos, 'nominal')

        self.assertEqual(grafo, grafo_original)
        self.assertEqual(modulos, modulos_original)
        self.assertEqual(resultados['nominal'], nominal_depois)

    def test_aceita_status_manutencao_nos_dados_e_controle_conforme_dados(self):
        grafo, modulos = _fixture_colonia()
        modulos['controle']['essencial'] = False
        modulos['agricultura']['status'] = 'manutencao'
        grafo_snapshot = copy.deepcopy(grafo)

        res = simular(grafo, modulos, {'id': 'escassez', 'energia_disponivel_kwh': 45.0})

        self.assertEqual(grafo, grafo_snapshot)
        self.assertEqual(res['modulos_sem_acesso'], ['agricultura', 'laboratorio'])
        # Sem controle como essencial, essenciais são habitat(18), medico(9), oxigenio(15) = 42 kWh!
        self.assertEqual(res['modulos_atendidos'][:3], ['habitat', 'medico', 'oxigenio'])
        self.assertFalse(any('ALERTA CRÍTICO' in a for a in res['alertas']))

    def test_validacoes_de_entrada(self):
        grafo, modulos = _fixture_colonia()
        with self.assertRaises(ValueError):
            simular(grafo, modulos, 'inexistente')
        with self.assertRaises(ValueError):
            simular({}, modulos, 'nominal')
        with self.assertRaises(ValueError):
            simular(grafo, modulos, {'id': 'falha', 'aresta_removida': ('armazenamento', 'medico')})
        with self.assertRaises(ValueError):
            simular(grafo, modulos, {'id': 'falha', 'modulo_manutencao': 'desconhecido'})
        with self.assertRaises(ValueError):
            simular(grafo, modulos, {'id': 'escassez', 'energia_disponivel_kwh': -5.0})


if __name__ == '__main__':
    unittest.main()
