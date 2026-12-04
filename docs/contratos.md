# Contratos de integração do SIGIC

Dados didáticos: IDs fixos `habitat`, `controle`, `armazenamento`, `agricultura`, `laboratorio`, `comunicacao`, `medico`, `oxigenio`. `MODULOS` é um dicionário por ID com `nome`, `consumo_kwh`, `prioridade`, `capacidade_kwh`, `comunicacao`, `status` e `essencial`. Menor prioridade numérica é atendida primeiro. Habitat, médico e oxigênio são essenciais; controle segue os dados. Status descreve o estado do módulo nos dados e deve ser interpretado pela simulação.

`ARESTAS` contém tuplas `(origem, destino, distancia_km)`. A rede nominal é não dirigida, com peso único não negativo em km. `construir_grafo(modulos=MODULOS, arestas=ARESTAS)` retorna `dict[str, dict[str, float]]`; `matriz_adjacencia(grafo)` retorna IDs ordenados e matriz, com zero na diagonal e `None` para ausência. Chamadas aos algoritmos não alteram o grafo de entrada.

- `bfs(grafo, origem)` e `dfs(grafo, origem)`: lista determinística de IDs alcançados; `conexoes_criticas(grafo, origem='armazenamento')`: lista `(a, b, IDs que perdem acesso)`. A lista de conexões críticas vazia não comprova que toda a rede esteja conectada.
- `dijkstra(grafo, origem, destino)`: `(caminho, distancia_km)` ou `None` se inalcançável; IDs inválidos geram `ValueError`.
- `simular(grafo, modulos, cenario)`, cenário `nominal`, `falha` ou `escassez`: dicionário com `nome`, `rota_medico`, `modulos_sem_acesso`, `energia_disponivel_kwh`, `demanda_kwh`, `perdas_kwh`, `modulos_atendidos`, `modulos_impactados` e `alertas`. Falha ou manutenção remove as conexões incidentes na cópia do cenário, sem alterar a rede nominal. Valores energéticos são kWh por intervalo simulado.

Os campos, formatos e hipóteses concretos devem ser conferidos contra os heads efetivamente integrados. Dijkstra minimiza distância; a otimização de perdas é outro indicador e não se deduz automaticamente da distância.
