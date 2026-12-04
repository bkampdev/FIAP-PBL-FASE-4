# Rotas por distância

`dijkstra(grafo, origem, destino)` recebe a adjacência produzida por
`construir_grafo`, com IDs como chaves e distâncias em quilômetros como pesos.
Retorna `(lista_de_ids, distancia_km)` ou `None` quando não há caminho.
Origem igual ao destino resulta em `([origem], 0.0)`. IDs desconhecidos,
vizinhos inexistentes e pesos negativos, não numéricos ou não finitos geram
`ValueError`. O grafo é validado integralmente e não é modificado.

Pesos são distâncias, não perdas energéticas: uma rota mais curta não prova
que seja a rota de menor perda. Em empate de distância a fila escolhe o ID em
ordem alfabética e mantém o primeiro predecessor encontrado; outros caminhos
de mesmo custo também são válidos. Os resultados usam aritmética de ponto
flutuante, portanto comparações de valores decimais podem exigir tolerância.

## Exemplo reproduzível

Esta malha pequena é **didática**, não representa a topologia final da
colônia. Execute na raiz do repositório:

```python
from copy import deepcopy
from arquivos_auxiliares.rotas import dijkstra

rede = {
    "armazenamento": {"controle": 2.0, "habitat": 4.0},
    "controle": {"armazenamento": 2.0, "medico": 3.0},
    "habitat": {"armazenamento": 4.0, "medico": 4.0},
    "medico": {"controle": 3.0, "habitat": 4.0},
    "oxigenio": {},
}
print(dijkstra(rede, "armazenamento", "medico"))
cenario = deepcopy(rede)
del cenario["controle"]["medico"]
del cenario["medico"]["controle"]
print(dijkstra(cenario, "armazenamento", "medico"))
print(dijkstra(rede, "armazenamento", "oxigenio"))
```

Saída esperada:

```text
(['armazenamento', 'controle', 'medico'], 5.0)
(['armazenamento', 'habitat', 'medico'], 8.0)
None
```

Conferência manual: armazenamento → controle → médico soma 2 + 3 = 5 km;
armazenamento → habitat → médico soma 4 + 4 = 8 km. São 3 km a menos. A
remoção dos dois sentidos ocorre somente na cópia do cenário e faz a segunda
rota ser escolhida. Para o menu e a gravação, repetir com os dados integrados
e conferir os valores reais dessa versão.

Para executar os testes: `python3 -m unittest discover -s tests -v`.
