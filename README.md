# SIGIC · Aurora Siger

Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia, desenvolvido pelo Grupo 34 para a Fase 4 da FIAP. A rede usa dados sintéticos de oito módulos. As conexões têm pesos em quilômetros. A simulação trabalha com energia em kWh por intervalo.

## Executar

Use Python 3.11 ou superior. O sistema usa a biblioteca padrão.

```sh
python3 codigo_fonte.py
python3 -m unittest discover -s tests -v
```

| Opção | Função |
| --- | --- |
| 1 | Mostrar a rede e a matriz de adjacência. |
| 2 | Consultar os dados de um módulo pelo ID. |
| 3 | Executar BFS e DFS e localizar conexões críticas em relação ao armazenamento. |
| 4 | Calcular a rota mínima entre dois módulos com Dijkstra. |
| 5 | Simular `nominal`, `falha` ou `escassez`. |
| 0 | Voltar da seleção de um módulo ou sair no menu principal. |

## Exemplos verificados

- Na opção 4, `armazenamento` → `medico` passa por `controle` e mede **3 km**.
- Na opção 5, `falha` remove a ligação `controle–medico` na cópia do cenário. A nova rota passa por `habitat` e mede **5 km**.
- Em `escassez`, há **40 kWh** disponíveis para **80 kWh** de demanda. A produção de oxigênio fica sem cobertura energética e gera alerta crítico.
- Na opção 3, a conexão `controle–oxigenio` aparece entre as que podem isolar um módulo essencial.

A [modelagem](docs/energia.md) explica a minimização de perdas em duas rotas. O [mapa em PDF](rede_colonia.pdf) e os [cenários](docs/cenarios.md) descrevem a mesma topologia que o menu. Veja [contratos](docs/contratos.md) para as interfaces em Python.
