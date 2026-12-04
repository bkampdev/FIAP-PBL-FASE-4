"""Exploração determinística de uma rede não dirigida e sua conectividade."""

from collections import deque


def _validar_origem(grafo, origem):
    if origem not in grafo:
        raise ValueError(f"Origem desconhecida: {origem}")


def bfs(grafo: dict[str, dict[str, float]], origem: str) -> list[str]:
    """Retorna os módulos alcançáveis por camadas; empates seguem o ID."""
    _validar_origem(grafo, origem)
    visitados = {origem}
    fila = deque([origem])
    ordem = []
    while fila:
        atual = fila.popleft()
        ordem.append(atual)
        for vizinho in sorted(grafo[atual]):
            if vizinho not in visitados:
                visitados.add(vizinho)
                fila.append(vizinho)
    return ordem


def dfs(grafo: dict[str, dict[str, float]], origem: str) -> list[str]:
    """Retorna os módulos em profundidade, escolhendo primeiro o menor ID."""
    _validar_origem(grafo, origem)
    visitados = set()
    pilha = [origem]
    ordem = []
    while pilha:
        atual = pilha.pop()
        if atual in visitados:
            continue
        visitados.add(atual)
        ordem.append(atual)
        pilha.extend(v for v in sorted(grafo[atual], reverse=True)
                     if v not in visitados)
    return ordem


def conexoes_criticas(
    grafo: dict[str, dict[str, float]], origem: str = 'armazenamento'
) -> list[tuple[str, str, list[str]]]:
    """Lista conexões cuja retirada isola módulos antes alcançáveis da origem."""
    alcance_inicial = set(bfs(grafo, origem))
    arestas = sorted({tuple(sorted((a, b))) for a, vizinhos in grafo.items()
                      for b in vizinhos if a != b})
    resultado = []
    for a, b in arestas:
        cenario = {modulo: vizinhos.copy() for modulo, vizinhos in grafo.items()}
        del cenario[a][b]
        del cenario[b][a]
        perdidos = sorted(alcance_inicial - set(bfs(cenario, origem)))
        if perdidos:
            resultado.append((a, b, perdidos))
    return resultado
