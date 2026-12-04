"""Caminho mínimo por distância em uma rede com pesos não negativos."""

import heapq
import math


def dijkstra(grafo: dict[str, dict[str, float]], origem: str, destino: str):
    """Retorna (caminho, distância em km), None se inalcançável, ou ValueError.

    Em empate, mantém o primeiro predecessor encontrado; a fila desempata
    módulos pela ordem alfabética de seus IDs.
    """
    if not isinstance(grafo, dict):
        raise ValueError("O grafo deve ser um dicionário")
    for modulo, vizinhos in grafo.items():
        if not isinstance(modulo, str) or not modulo or not isinstance(vizinhos, dict):
            raise ValueError("ID ou adjacências inválidos")
        for vizinho, peso in vizinhos.items():
            if not isinstance(vizinho, str) or vizinho not in grafo:
                raise ValueError(f"ID de vizinho inválido: {vizinho!r}")
            if isinstance(peso, bool) or not isinstance(peso, (int, float)):
                raise ValueError(f"Peso inválido: {peso!r}")
            try:
                valido = math.isfinite(peso) and peso >= 0
            except OverflowError:
                valido = False
            if not valido:
                raise ValueError(f"Peso inválido: {peso!r}")
    if (not isinstance(origem, str) or origem not in grafo or
            not isinstance(destino, str) or destino not in grafo):
        raise ValueError("Origem ou destino inválido")

    distancias = {origem: 0.0}
    anteriores = {}
    fila = [(0.0, origem)]
    while fila:
        distancia, atual = heapq.heappop(fila)
        if distancia != distancias[atual]:
            continue
        if atual == destino:
            caminho = [atual]
            while atual in anteriores:
                atual = anteriores[atual]
                caminho.append(atual)
            return caminho[::-1], distancia
        for vizinho, peso in grafo[atual].items():
            nova_distancia = distancia + peso
            if not math.isfinite(nova_distancia):
                raise ValueError("Distância acumulada fora do intervalo representável")
            if nova_distancia < distancias.get(vizinho, math.inf):
                distancias[vizinho] = nova_distancia
                anteriores[vizinho] = atual
                heapq.heappush(fila, (nova_distancia, vizinho))
    return None
