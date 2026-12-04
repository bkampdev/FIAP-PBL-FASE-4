"""Dados sintéticos e representações da rede de Aurora Siger.

Consumos em kWh por intervalo, capacidades em kWh e distâncias em km.
"""

from math import isfinite

MODULOS = {
    'habitat': {'nome': 'Habitação', 'consumo_kwh': 18.0, 'prioridade': 1, 'capacidade_kwh': 5.0, 'comunicacao': True, 'status': 'ativo', 'essencial': True},
    'controle': {'nome': 'Controle', 'consumo_kwh': 8.0, 'prioridade': 1, 'capacidade_kwh': 3.0, 'comunicacao': True, 'status': 'ativo', 'essencial': True},
    'armazenamento': {'nome': 'Armazenamento de energia', 'consumo_kwh': 2.0, 'prioridade': 2, 'capacidade_kwh': 150.0, 'comunicacao': True, 'status': 'ativo', 'essencial': False},
    'agricultura': {'nome': 'Agricultura', 'consumo_kwh': 12.0, 'prioridade': 3, 'capacidade_kwh': 2.0, 'comunicacao': True, 'status': 'ativo', 'essencial': False},
    'laboratorio': {'nome': 'Laboratório', 'consumo_kwh': 10.0, 'prioridade': 4, 'capacidade_kwh': 2.0, 'comunicacao': True, 'status': 'ativo', 'essencial': False},
    'comunicacao': {'nome': 'Comunicação', 'consumo_kwh': 6.0, 'prioridade': 2, 'capacidade_kwh': 2.0, 'comunicacao': True, 'status': 'ativo', 'essencial': False},
    'medico': {'nome': 'Suporte médico', 'consumo_kwh': 9.0, 'prioridade': 1, 'capacidade_kwh': 4.0, 'comunicacao': True, 'status': 'ativo', 'essencial': True},
    'oxigenio': {'nome': 'Produção de oxigênio', 'consumo_kwh': 15.0, 'prioridade': 1, 'capacidade_kwh': 4.0, 'comunicacao': True, 'status': 'ativo', 'essencial': True},
}

# Ligações não dirigidas: origem, destino e distância em km.
ARESTAS = [
    ('armazenamento', 'controle', 1.0),
    ('controle', 'medico', 2.0),
    ('armazenamento', 'habitat', 2.0),
    ('habitat', 'medico', 3.0),
    ('controle', 'comunicacao', 1.0),
    ('controle', 'oxigenio', 2.0),
    ('habitat', 'agricultura', 2.0),
    ('agricultura', 'laboratorio', 1.0),
]


def construir_grafo(modulos=MODULOS, arestas=ARESTAS):
    """Deriva adjacência simétrica sem modificar os dados recebidos."""
    grafo = {modulo: {} for modulo in modulos}
    for origem, destino, distancia in arestas:
        if origem not in grafo or destino not in grafo:
            raise ValueError('Aresta referencia módulo inexistente')
        if origem == destino or destino in grafo[origem]:
            raise ValueError('Laço ou ligação duplicada')
        if isinstance(distancia, bool) or not isinstance(distancia, (int, float)) or not isfinite(distancia) or distancia < 0:
            raise ValueError('Distância deve ser um número finito não negativo')
        grafo[origem][destino] = float(distancia)
        grafo[destino][origem] = float(distancia)
    return grafo


def matriz_adjacencia(grafo):
    """Retorna IDs ordenados e matriz: None ausente, zero na diagonal."""
    ids = sorted(grafo)
    matriz = [[0 if origem == destino else grafo[origem].get(destino)
               for destino in ids] for origem in ids]
    return ids, matriz
