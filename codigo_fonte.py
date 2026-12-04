"""Menu do SIGIC. Os cálculos e dados pertencem a arquivos_auxiliares."""

from types import SimpleNamespace


def carregar_api():
    from arquivos_auxiliares.dados import MODULOS, ARESTAS, construir_grafo, matriz_adjacencia
    from arquivos_auxiliares.exploracao import bfs, dfs, conexoes_criticas
    from arquivos_auxiliares.rotas import dijkstra
    from arquivos_auxiliares.cenarios import simular
    return SimpleNamespace(**locals())


def escolher_modulo(modulos, mensagem):
    while True:
        valor = input(mensagem).strip().lower()
        if valor == '0':
            return None
        if valor in modulos:
            return valor
        print('Módulo desconhecido. Informe um ID da rede ou 0 para voltar.')


def exibir_rede(api, grafo):
    print(f'Rede: {len(grafo)} módulos e {len(api.ARESTAS)} conexões (km).')
    for origem in sorted(grafo):
        vizinhos = ', '.join(f'{destino}: {peso:g} km' for destino, peso in sorted(grafo[origem].items()))
        print(f'{origem}: {vizinhos or "sem conexões"}')
    ids, matriz = api.matriz_adjacencia(grafo)
    print(f'Matriz de adjacência: {len(ids)} x {len(ids)} (— = sem conexão)')
    print('IDs:', ', '.join(ids))
    for identificador, linha in zip(ids, matriz):
        print(identificador + ': ' + ' '.join('—' if valor is None else str(valor) for valor in linha))


def menu(api):
    grafo = api.construir_grafo()
    try:
        while True:
            print('\nSIGIC — 1 Rede | 2 Módulo | 3 Conectividade | 4 Rota | 5 Simular | 0 Sair')
            opcao = input('Opção: ').strip()
            if opcao == '0':
                break
            if opcao == '1':
                exibir_rede(api, grafo)
            elif opcao == '2':
                modulo = escolher_modulo(api.MODULOS, 'ID do módulo (0 volta): ')
                if modulo is not None:
                    print(f'{modulo}:')
                    for chave, valor in api.MODULOS[modulo].items():
                        print(f'  {chave}: {valor}')
            elif opcao == '3':
                origem = escolher_modulo(api.MODULOS, 'Origem (0 volta): ')
                if origem is not None:
                    print('BFS:', ' -> '.join(api.bfs(grafo, origem)))
                    print('DFS:', ' -> '.join(api.dfs(grafo, origem)))
                    criticas = api.conexoes_criticas(grafo, 'armazenamento')
                    print('Conexões críticas em relação ao armazenamento:')
                    if not criticas:
                        print('  Nenhuma.')
                    for a, b, perdidos in criticas:
                        detalhes = [x + (' (essencial)' if api.MODULOS[x].get('essencial') else '') for x in perdidos]
                        print(f'  {a} — {b}: {", ".join(detalhes)}')
            elif opcao == '4':
                origem = escolher_modulo(api.MODULOS, 'Origem (0 volta): ')
                if origem is None:
                    continue
                destino = escolher_modulo(api.MODULOS, 'Destino (0 volta): ')
                if destino is None:
                    continue
                rota = api.dijkstra(grafo, origem, destino)
                if rota is None:
                    print('Rota indisponível.')
                else:
                    caminho, distancia = rota
                    print(f'Rota: {" -> ".join(caminho)} | distância: {distancia:g} km')
            elif opcao == '5':
                cenario = input('Cenário (nominal/falha/escassez; 0 volta): ').strip().lower()
                if cenario == '0':
                    continue
                if cenario not in ('nominal', 'falha', 'escassez'):
                    print('Cenário inválido.')
                    continue
                resultado = api.simular(grafo, api.MODULOS, cenario)
                for chave, valor in resultado.items():
                    unidade = ' kWh' if chave.endswith('_kwh') else ''
                    print(f'{chave}: {valor}{unidade}')
            else:
                print('Opção inválida. Escolha uma opção do menu.')
    except (EOFError, StopIteration):
        pass
    print('Encerrando SIGIC.')


if __name__ == '__main__':
    try:
        api = carregar_api()
    except ModuleNotFoundError as erro:
        if erro.name and (erro.name == 'arquivos_auxiliares' or erro.name.startswith('arquivos_auxiliares.')):
            raise SystemExit('Módulos do projeto ainda não estão disponíveis em arquivos_auxiliares/.') from erro
        raise
    menu(api)
