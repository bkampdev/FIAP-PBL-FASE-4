"""Simulação de cenários operacionais da colônia lunar Aurora Siger.

Cenários padrão suportados:
- ``nominal``: operação com a malha íntegra e capacidade nominal do armazenamento.
- ``falha``: retirada de uma ligação da rota nominal de menor custo (ou falha /
  manutenção configurada) em uma cópia do grafo, sem alterar a malha nominal.
- ``escassez``: operação com energia disponível insuficiente, atendendo primeiro
  módulos essenciais e menores prioridades, emitindo alertas para toda falta
  essencial.

Unidades mantidas sem mistura:
- Distâncias de rotas (Dijkstra): km.
- Demanda, energia disponível e perdas energéticas por intervalo: kWh.
- Coeficientes sintéticos do modelo de perdas: 1/kWh.
- Eficiência ilustrativa de distribuição: %.
"""

import math
from numbers import Real

from .energia import otimizar_perdas
from .exploracao import bfs
from .rotas import dijkstra

CENARIOS_VALIDOS = ('nominal', 'falha', 'escassez')
ESSENCIAIS_BASE = frozenset({'habitat', 'medico', 'oxigenio'})
STATUS_INDISPONIVEIS = frozenset({
    'manutencao',
    'manutenção',
    'inativo',
    'desligado',
    'encerrado',
})

ORIGEM_PADRAO = 'armazenamento'
DESTINO_MEDICO_PADRAO = 'medico'

# Coeficientes sintéticos alinhados à modelagem de perdas (#5), em 1/kWh.
COEF_A_PADRAO = 0.002
COEF_B_PADRAO = 0.003

# Fração padrão da demanda nominal disponível no cenário de escassez (50%).
FATOR_ESCASSEZ_PADRAO = 0.5


def _validar_numero_nao_negativo(nome: str, valor) -> float:
    if isinstance(valor, bool) or not isinstance(valor, Real):
        raise ValueError(f'{nome} deve ser um número real não negativo')
    try:
        numero = float(valor)
    except OverflowError as erro:
        raise ValueError(f'{nome} fora do intervalo finito') from erro
    if not math.isfinite(numero) or numero < 0:
        raise ValueError(f'{nome} deve ser finito e não negativo')
    return numero


def _copiar_grafo(grafo: dict[str, dict[str, float]]) -> dict[str, dict[str, float]]:
    return {modulo: dict(vizinhos) for modulo, vizinhos in grafo.items()}


def _eh_essencial(modulo_id: str, dados_modulo: dict) -> bool:
    if 'essencial' in dados_modulo:
        return bool(dados_modulo['essencial'])
    return modulo_id in ESSENCIAIS_BASE


def _esta_indisponivel(dados_modulo: dict) -> bool:
    status = str(dados_modulo.get('status', 'ativo')).strip().lower()
    return status in STATUS_INDISPONIVEIS


def _validar_entradas(grafo: dict[str, dict[str, float]], modulos: dict[str, dict]) -> None:
    if not isinstance(grafo, dict) or not grafo:
        raise ValueError('O grafo deve ser um dicionário não vazio')
    if not isinstance(modulos, dict) or not modulos:
        raise ValueError('O dicionário de módulos deve ser não vazio')
    if set(grafo) != set(modulos):
        raise ValueError('Os IDs do grafo e do dicionário de módulos devem coincidir')

    for modulo_id, vizinhos in grafo.items():
        if not isinstance(modulo_id, str) or not modulo_id or not isinstance(vizinhos, dict):
            raise ValueError(f'Adjacência inválida para o módulo {modulo_id!r}')
        for vizinho, peso in vizinhos.items():
            if not isinstance(vizinho, str) or vizinho not in grafo:
                raise ValueError(f'Vizinho desconhecido em {modulo_id!r}: {vizinho!r}')
            _validar_numero_nao_negativo(f'distância({modulo_id}, {vizinho})', peso)

    for modulo_id, dados in modulos.items():
        if not isinstance(dados, dict):
            raise ValueError(f'Registro inválido para o módulo {modulo_id!r}')
        if 'consumo_kwh' not in dados:
            raise ValueError(f'Módulo {modulo_id!r} sem campo consumo_kwh')
        _validar_numero_nao_negativo(f'consumo_kwh({modulo_id})', dados['consumo_kwh'])
        if 'prioridade' not in dados:
            raise ValueError(f'Módulo {modulo_id!r} sem campo prioridade')
        prioridade = dados['prioridade']
        if isinstance(prioridade, bool) or not isinstance(prioridade, int):
            raise ValueError(f'prioridade({modulo_id}) deve ser um inteiro')
        if 'capacidade_kwh' in dados:
            _validar_numero_nao_negativo(f'capacidade_kwh({modulo_id})', dados['capacidade_kwh'])


def _normalizar_cenario(cenario) -> tuple[str, dict]:
    if isinstance(cenario, str):
        tipo = cenario.strip().lower()
        if tipo not in CENARIOS_VALIDOS:
            raise ValueError(
                f"Cenário desconhecido: {cenario!r}. Use 'nominal', 'falha' ou 'escassez'."
            )
        return tipo, {}
    if isinstance(cenario, dict):
        bruto = cenario.get('id', cenario.get('tipo', cenario.get('cenario')))
        if not isinstance(bruto, str):
            raise ValueError("Cenário em dict deve informar 'id' ('nominal', 'falha' ou 'escassez')")
        tipo = bruto.strip().lower()
        if tipo not in CENARIOS_VALIDOS:
            raise ValueError(
                f"Cenário desconhecido: {bruto!r}. Use 'nominal', 'falha' ou 'escassez'."
            )
        return tipo, dict(cenario)
    raise ValueError('cenario deve ser uma string ou um dicionário de configuração')


def _remover_aresta(grafo_cenario: dict[str, dict[str, float]], u: str, v: str) -> None:
    if u not in grafo_cenario or v not in grafo_cenario:
        raise ValueError(f'Aresta referencia módulo inexistente: ({u!r}, {v!r})')
    if v not in grafo_cenario[u] and u not in grafo_cenario[v]:
        raise ValueError(f'Aresta inexistente na malha: ({u!r}, {v!r})')
    grafo_cenario[u].pop(v, None)
    grafo_cenario[v].pop(u, None)


def _excluir_incidentes_modulo(grafo_cenario: dict[str, dict[str, float]], modulo_id: str) -> None:
    if modulo_id not in grafo_cenario:
        raise ValueError(f'Módulo desconhecido para manutenção/encerramento: {modulo_id!r}')
    for vizinho in list(grafo_cenario[modulo_id]):
        grafo_cenario[vizinho].pop(modulo_id, None)
    grafo_cenario[modulo_id].clear()
    for vizinhos in grafo_cenario.values():
        vizinhos.pop(modulo_id, None)


def _caminho_ativo(grafo_cenario: dict[str, dict[str, float]], caminho: list[str] | None) -> bool:
    if not caminho or len(caminho) < 2:
        return False
    return all(
        destino in grafo_cenario.get(origem, {})
        for origem, destino in zip(caminho, caminho[1:])
    )


def _identificar_rotas_independentes(
    grafo_nominal: dict[str, dict[str, float]],
    origem: str,
    destino: str,
) -> tuple[list[str] | None, list[str] | None]:
    """Obtém a rota A (menor distância nominal) e a rota B sem arestas em comum."""
    rota_a_res = dijkstra(grafo_nominal, origem, destino)
    if rota_a_res is None:
        return None, None
    rota_a = rota_a_res[0]
    if len(rota_a) < 2:
        return rota_a, None

    copia_sem_a = _copiar_grafo(grafo_nominal)
    for u, v in zip(rota_a, rota_a[1:]):
        copia_sem_a[u].pop(v, None)
        copia_sem_a[v].pop(u, None)
    rota_b_res = dijkstra(copia_sem_a, origem, destino)
    rota_b = rota_b_res[0] if rota_b_res is not None else None
    return rota_a, rota_b


def _energia_disponivel_padrao(
    modulos: dict[str, dict],
    origem: str,
    demanda_total_kwh: float,
) -> float:
    dados_origem = modulos[origem]
    if 'capacidade_kwh' in dados_origem:
        return float(dados_origem['capacidade_kwh'])
    capacidades = [float(d['capacidade_kwh']) for d in modulos.values() if 'capacidade_kwh' in d]
    if capacidades:
        return float(sum(capacidades))
    return float(demanda_total_kwh)


def _chave_prioridade(modulo_id: str, modulos: dict[str, dict]) -> tuple[bool, int, str]:
    """Ordena essenciais primeiro, depois menor prioridade numérica e, no empate, ID."""
    dados = modulos[modulo_id]
    return (not _eh_essencial(modulo_id, dados), int(dados['prioridade']), modulo_id)


def simular(
    grafo: dict[str, dict[str, float]],
    modulos: dict[str, dict],
    cenario: str | dict,
) -> dict:
    """Executa a simulação de um cenário operacional sem modificar grafo ou modulos.

    Parâmetros
    ----------
    grafo:
        Dicionário de adjacências simétricas (km), saída de ``construir_grafo``.
    modulos:
        Dicionário de metadados dos módulos (consumo_kwh, prioridade, status,
        essencial, capacidade_kwh).
    cenario:
        Identificador ``'nominal'``, ``'falha'`` ou ``'escassez'``, ou um
        dicionário com ``'id'`` e parâmetros opcionais de cenário
        (``aresta_removida``, ``arestas_removidas``, ``modulo_manutencao``,
        ``modulos_manutencao``, ``energia_disponivel_kwh``, ``coef_a``,
        ``coef_b``, ``capacidade_a_kwh``, ``capacidade_b_kwh``, ``nome``).

    Retorna
    -------
    dict
        Dicionário contendo as chaves de contrato: ``nome``, ``rota_medico``,
        ``modulos_sem_acesso``, ``energia_disponivel_kwh``, ``demanda_kwh``,
        ``perdas_kwh``, ``modulos_atendidos``, ``modulos_impactados`` e
        ``alertas``, além de indicadores comparativos de referência vs.
        otimizado (``perda_referencia_kwh``, ``perda_otimizada_kwh``,
        ``economia_perda_kwh``, ``eficiencia_referencia_pct`` e
        ``eficiencia_otimizada_pct``) quando o modelo de perdas é aplicável.
    """
    _validar_entradas(grafo, modulos)
    tipo, config = _normalizar_cenario(cenario)

    origem = config.get('origem', ORIGEM_PADRAO)
    destino_medico = config.get('destino', DESTINO_MEDICO_PADRAO)
    if origem not in grafo or destino_medico not in grafo:
        raise ValueError(f'Origem ({origem!r}) ou destino ({destino_medico!r}) ausente no grafo')

    coef_a = _validar_numero_nao_negativo('coef_a', config.get('coef_a', COEF_A_PADRAO))
    coef_b = _validar_numero_nao_negativo('coef_b', config.get('coef_b', COEF_B_PADRAO))

    grafo_cenario = _copiar_grafo(grafo)
    modulos_cenario = {m: dict(dados) for m, dados in modulos.items()}
    alertas: list[str] = []

    rota_nominal = dijkstra(grafo, origem, destino_medico)
    rota_a_nominal, rota_b_nominal = _identificar_rotas_independentes(
        grafo, origem, destino_medico
    )

    # Aplica manutenção/encerramento já presentes no status dos módulos recebidos.
    modulos_em_manutencao: list[str] = []
    for modulo_id in sorted(modulos_cenario):
        if _esta_indisponivel(modulos_cenario[modulo_id]):
            _excluir_incidentes_modulo(grafo_cenario, modulo_id)
            modulos_em_manutencao.append(modulo_id)

    arestas_removidas: list[tuple[str, str]] = []
    modulos_manutencao_config: list[str] = []

    if tipo == 'falha':
        if 'modulo_manutencao' in config and config['modulo_manutencao'] is not None:
            modulos_manutencao_config.append(config['modulo_manutencao'])
        if 'modulos_manutencao' in config and config['modulos_manutencao'] is not None:
            modulos_manutencao_config.extend(config['modulos_manutencao'])

        if 'aresta_removida' in config and config['aresta_removida'] is not None:
            u, v = config['aresta_removida']
            arestas_removidas.append((u, v))
        if 'arestas_removidas' in config and config['arestas_removidas'] is not None:
            for u, v in config['arestas_removidas']:
                arestas_removidas.append((u, v))

        # Falha padrão: retirar uma ligação da rota nominal de menor custo até o médico.
        if not arestas_removidas and not modulos_manutencao_config:
            if rota_nominal is not None and len(rota_nominal[0]) >= 2:
                caminho_nom = rota_nominal[0]
                arestas_removidas.append((caminho_nom[-2], caminho_nom[-1]))
            else:
                alertas.append(
                    f'Não há ligação nominal disponível entre {origem} e {destino_medico} para simular falha.'
                )

        for modulo_id in modulos_manutencao_config:
            _excluir_incidentes_modulo(grafo_cenario, modulo_id)
            modulos_cenario[modulo_id]['status'] = 'manutencao'
            if modulo_id not in modulos_em_manutencao:
                modulos_em_manutencao.append(modulo_id)

        for u, v in arestas_removidas:
            _remover_aresta(grafo_cenario, u, v)

    # Conectividade e rota mínima na cópia do cenário (em km).
    if origem in modulos_em_manutencao:
        alcancaveis: set[str] = set()
        rota_medico = None
    else:
        alcancaveis = set(bfs(grafo_cenario, origem))
        rota_medico = dijkstra(grafo_cenario, origem, destino_medico)

    modulos_sem_acesso = sorted(
        modulo_id
        for modulo_id in grafo_cenario
        if modulo_id not in alcancaveis or modulo_id in modulos_em_manutencao
    )

    if tipo == 'falha':
        if modulos_manutencao_config:
            alertas.append(
                'Manutenção de módulo (incidentes excluídos na cópia): '
                + ', '.join(modulos_manutencao_config)
                + '.'
            )
        if arestas_removidas:
            lista_arestas = ', '.join(f'{u}-{v}' for u, v in arestas_removidas)
            if rota_medico is not None and rota_nominal is not None and rota_medico[0] != rota_nominal[0]:
                caminho_str = ' -> '.join(rota_medico[0])
                alertas.append(
                    f'Falha na ligação {lista_arestas}: rota alternativa para {destino_medico} '
                    f'ativada via {caminho_str} ({rota_medico[1]:g} km).'
                )
            elif rota_medico is None:
                alertas.append(
                    f'Falha na ligação {lista_arestas}: módulo {destino_medico} ficou sem rota '
                    f'a partir de {origem}.'
                )
            else:
                alertas.append(
                    f'Falha na ligação {lista_arestas}: rota para {destino_medico} mantida em '
                    f'{rota_medico[1]:g} km.'
                )
        elif modulos_manutencao_config and rota_medico is not None and rota_nominal is not None:
            if rota_medico[0] != rota_nominal[0]:
                caminho_str = ' -> '.join(rota_medico[0])
                alertas.append(
                    f'Rota alternativa para {destino_medico} ativada via {caminho_str} '
                    f'({rota_medico[1]:g} km).'
                )

    for modulo_id in modulos_sem_acesso:
        if _eh_essencial(modulo_id, modulos_cenario[modulo_id]):
            alertas.append(
                f'ALERTA CRÍTICO: módulo essencial sem acesso à rede: {modulo_id}.'
            )

    if modulos_sem_acesso:
        nao_essenciais_isolados = [
            m for m in modulos_sem_acesso if not _eh_essencial(m, modulos_cenario[m])
        ]
        if nao_essenciais_isolados:
            alertas.append(
                'Módulos não essenciais sem acesso à rede: '
                + ', '.join(nao_essenciais_isolados)
                + '.'
            )

    # Demanda total e energia disponível no intervalo simulado (em kWh).
    demanda_kwh = float(sum(float(d['consumo_kwh']) for d in modulos_cenario.values()))
    if 'energia_disponivel_kwh' in config and config['energia_disponivel_kwh'] is not None:
        energia_disponivel_kwh = _validar_numero_nao_negativo(
            'energia_disponivel_kwh', config['energia_disponivel_kwh']
        )
    elif tipo == 'escassez':
        energia_disponivel_kwh = round(demanda_kwh * FATOR_ESCASSEZ_PADRAO, 6)
    else:
        energia_disponivel_kwh = _energia_disponivel_padrao(
            modulos_cenario, origem, demanda_kwh
        )

    if origem in modulos_em_manutencao and 'energia_disponivel_kwh' not in config:
        energia_disponivel_kwh = 0.0

    if energia_disponivel_kwh < demanda_kwh:
        alertas.append(
            f'Escassez de energia: disponibilidade de {energia_disponivel_kwh:g} kWh '
            f'para demanda total de {demanda_kwh:g} kWh.'
        )

    # Alocação de energia por prioridade: essenciais primeiro, depois menor prioridade, depois ID.
    sem_acesso_set = set(modulos_sem_acesso)
    elegiveis = sorted(
        (m for m in modulos_cenario if m not in sem_acesso_set),
        key=lambda m: _chave_prioridade(m, modulos_cenario),
    )

    saldo_kwh = energia_disponivel_kwh
    modulos_atendidos: list[str] = []
    impactados_energia: list[str] = []
    essenciais_sem_energia: list[str] = []
    nao_essenciais_suspensos: list[str] = []

    essenciais_elegiveis = [m for m in elegiveis if _eh_essencial(m, modulos_cenario[m])]
    nao_essenciais_elegiveis = [m for m in elegiveis if not _eh_essencial(m, modulos_cenario[m])]

    for modulo_id in essenciais_elegiveis:
        consumo = float(modulos_cenario[modulo_id]['consumo_kwh'])
        if consumo <= saldo_kwh + 1e-12:
            modulos_atendidos.append(modulo_id)
            saldo_kwh = max(0.0, saldo_kwh - consumo)
        else:
            impactados_energia.append(modulo_id)
            essenciais_sem_energia.append(modulo_id)
            alertas.append(
                f'ALERTA CRÍTICO: falta de cobertura energética para o módulo essencial '
                f'{modulo_id} (demanda de {consumo:g} kWh).'
            )

    ha_falta_essencial_energia = bool(essenciais_sem_energia)
    for modulo_id in nao_essenciais_elegiveis:
        consumo = float(modulos_cenario[modulo_id]['consumo_kwh'])
        if not ha_falta_essencial_energia and consumo <= saldo_kwh + 1e-12:
            modulos_atendidos.append(modulo_id)
            saldo_kwh = max(0.0, saldo_kwh - consumo)
        else:
            impactados_energia.append(modulo_id)
            if ha_falta_essencial_energia:
                nao_essenciais_suspensos.append(modulo_id)

    if nao_essenciais_suspensos:
        alertas.append(
            'Cargas não essenciais suspensas por prioridade enquanto houver déficit essencial: '
            + ', '.join(nao_essenciais_suspensos)
            + '.'
        )

    impactados_unicos = list(dict.fromkeys(modulos_sem_acesso + impactados_energia))
    modulos_impactados = sorted(
        impactados_unicos,
        key=lambda m: _chave_prioridade(m, modulos_cenario),
    )

    energia_distribuida_kwh = float(
        sum(float(modulos_cenario[m]['consumo_kwh']) for m in modulos_atendidos)
    )

    # Modelagem de perdas energéticas (#5) coerente com as rotas disponíveis na cópia do cenário.
    rota_a_ativa = _caminho_ativo(grafo_cenario, rota_a_nominal)
    rota_b_ativa = _caminho_ativo(grafo_cenario, rota_b_nominal)

    perdas_kwh = None
    comparacao_energia: dict[str, float] = {}

    if rota_a_ativa or rota_b_ativa:
        cap_a_cfg = config.get('capacidade_a_kwh')
        cap_b_cfg = config.get('capacidade_b_kwh')
        cap_a = (
            0.0
            if not rota_a_ativa
            else (
                energia_distribuida_kwh
                if cap_a_cfg is None
                else _validar_numero_nao_negativo('capacidade_a_kwh', cap_a_cfg)
            )
        )
        cap_b = (
            0.0
            if not rota_b_ativa
            else (
                energia_distribuida_kwh
                if cap_b_cfg is None
                else _validar_numero_nao_negativo('capacidade_b_kwh', cap_b_cfg)
            )
        )

        resultado_perdas = otimizar_perdas(
            energia_distribuida_kwh,
            coef_a,
            coef_b,
            capacidade_a=cap_a,
            capacidade_b=cap_b,
        )

        perda_opt = round(float(resultado_perdas['perda_kwh']), 6)
        perda_ref = round(float(resultado_perdas['perda_referencia_kwh']), 6)
        economia = round(max(0.0, perda_ref - perda_opt), 6)
        perdas_kwh = perda_opt
        comparacao_energia['perda_referencia_kwh'] = perda_ref
        comparacao_energia['perda_otimizada_kwh'] = perda_opt
        comparacao_energia['economia_perda_kwh'] = economia
        if energia_distribuida_kwh > 0:
            ef_ref = round(((energia_distribuida_kwh - perda_ref) / energia_distribuida_kwh) * 100.0, 4)
            ef_opt = round(((energia_distribuida_kwh - perda_opt) / energia_distribuida_kwh) * 100.0, 4)
            comparacao_energia['eficiencia_referencia_pct'] = ef_ref
            comparacao_energia['eficiencia_otimizada_pct'] = ef_opt

        if tipo == 'falha' and rota_a_nominal and rota_b_nominal and (rota_a_ativa != rota_b_ativa):
            rota_perdida = 'A' if not rota_a_ativa else 'B'
            rota_restante = 'B' if not rota_a_ativa else 'A'
            detalhe_ef = (
                f" (eficiência ilustrativa de {comparacao_energia['eficiencia_otimizada_pct']:g}%)"
                if 'eficiencia_otimizada_pct' in comparacao_energia
                else ''
            )
            alertas.append(
                f'Rota {rota_perdida} indisponível: distribuição concentrada na rota '
                f'{rota_restante} com perda de {perda_opt:g} kWh{detalhe_ef}.'
            )
    elif energia_distribuida_kwh == 0.0:
        perdas_kwh = 0.0
    else:
        alertas.append(
            f'Modelo de perdas em duas rotas não aplicável: nenhuma rota ativa entre '
            f'{origem} e {destino_medico}.'
        )

    # Nome descritivo do cenário.
    if 'nome' in config and config['nome']:
        nome_cenario = str(config['nome'])
    elif tipo == 'nominal':
        nome_cenario = 'Operação nominal'
    elif tipo == 'falha':
        partes = []
        if arestas_removidas:
            partes.append('ligação ' + ', '.join(f'{u}-{v}' for u, v in arestas_removidas))
        if modulos_manutencao_config:
            partes.append('manutenção ' + ', '.join(modulos_manutencao_config))
        detalhe = ' e '.join(partes) if partes else 'rede alterada'
        nome_cenario = f'Falha ({detalhe})'
    else:
        nome_cenario = f'Escassez de energia ({energia_disponivel_kwh:g} kWh disponíveis)'

    resultado = {
        'nome': nome_cenario,
        'rota_medico': rota_medico,
        'modulos_sem_acesso': modulos_sem_acesso,
        'energia_disponivel_kwh': float(energia_disponivel_kwh),
        'demanda_kwh': float(demanda_kwh),
        'perdas_kwh': perdas_kwh,
    }
    resultado.update(comparacao_energia)
    resultado['modulos_atendidos'] = modulos_atendidos
    resultado['modulos_impactados'] = modulos_impactados
    resultado['alertas'] = alertas
    return resultado


def comparar_cenarios(
    grafo: dict[str, dict[str, float]],
    modulos: dict[str, dict],
    cenarios: tuple[str, ...] = CENARIOS_VALIDOS,
) -> dict[str, dict]:
    """Executa múltiplos cenários consecutivos sobre a mesma rede nominal imutável."""
    return {cenario: simular(grafo, modulos, cenario) for cenario in cenarios}
