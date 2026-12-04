"""Modelo didático de perdas em duas rotas independentes de energia."""

import math
from numbers import Real


def _nao_negativo(nome, valor):
    if isinstance(valor, bool) or not isinstance(valor, Real):
        raise TypeError(f'{nome} deve ser um número real não negativo')
    try:
        numero = float(valor)
    except OverflowError as erro:
        raise ValueError(f'{nome} deve ser finito') from erro
    if not math.isfinite(numero) or numero < 0:
        raise ValueError(f'{nome} deve ser finito e não negativo')
    return numero


def otimizar_perdas(demanda_kwh, coef_a, coef_b, capacidade_a=None, capacidade_b=None):
    """Minimiza a*x² + b*(D-x)² respeitando capacidades em kWh.

    A referência é a divisão meio a meio limitada ao intervalo viável.
    Coeficientes são dados em 1/kWh. Não consulta nem modifica a rede.
    """
    demanda = _nao_negativo('demanda_kwh', demanda_kwh)
    a = _nao_negativo('coef_a', coef_a)
    b = _nao_negativo('coef_b', coef_b)
    ca = demanda if capacidade_a is None else _nao_negativo('capacidade_a', capacidade_a)
    cb = demanda if capacidade_b is None else _nao_negativo('capacidade_b', capacidade_b)
    inferior = max(0.0, demanda - cb)
    superior = min(demanda, ca)
    if inferior > superior:
        raise ValueError('Demanda inviável para as capacidades informadas')

    referencia = min(superior, max(inferior, demanda / 2.0))
    escala = max(a, b)
    estacionario = referencia if escala == 0 else demanda * ((b / escala) / (a / escala + b / escala))
    candidatos = [inferior, superior]
    if inferior <= estacionario <= superior:
        candidatos.append(estacionario)

    def perda(x):
        # Multiplicar o coeficiente primeiro evita overflow intermediário em x².
        return (a * x) * x + (b * (demanda - x)) * (demanda - x)

    x_a = min(candidatos, key=perda) if escala else referencia
    perda_otima = perda(x_a)
    perda_referencia = perda(referencia)
    if not math.isfinite(perda_otima) or not math.isfinite(perda_referencia):
        raise ValueError('As perdas calculadas excedem o limite numérico')
    return {'x_a_kwh': float(x_a), 'x_b_kwh': float(demanda - x_a),
            'perda_kwh': float(perda_otima),
            'perda_referencia_kwh': float(perda_referencia)}
