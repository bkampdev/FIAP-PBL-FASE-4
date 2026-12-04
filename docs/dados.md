# Dados sintéticos da Aurora Siger

Os valores são exemplos didáticos, não medições. `consumo_kwh` representa energia consumida em um intervalo simulado; `capacidade_kwh` é a capacidade de armazenamento de energia do módulo, em kWh. Prioridade menor recebe atendimento primeiro; empates dependem do algoritmo consumidor. `comunicacao` indica necessidade de comunicação, `status` começa como `ativo` e `essencial` identifica habitat, controle, medico e oxigenio. Os nomes sem acentos são IDs estáveis, não rótulos de apresentação.

## Estruturas e topologia

O dicionário `MODULOS` permite consulta por ID e associa os atributos de cada módulo. A lista `ARESTAS` reúne as conexões; cada tupla fixa registra origem, destino e distância em quilômetros. `construir_grafo` deriva dela um dicionário de vizinhos (lista de adjacência), útil para percorrer a rede; `matriz_adjacencia` deriva uma lista de listas da adjacência, útil para visualizar conexões entre todos os pares. Ela retorna também os IDs em ordem alfabética: `None` significa ausência de ligação, inclusive quando uma ligação de distância zero for válida; a diagonal é zero.

As ligações são não dirigidas, de peso único não negativo igual à distância em km; não representam perda de energia. A rede nominal conecta todos os módulos. Os dois caminhos armazenamento → controle → medico (1 + 2 = 3 km) e armazenamento → habitat → medico (2 + 3 = 5 km) permitem demonstrar rota alternativa. A aresta agricultura–laboratorio é crítica: sua remoção isola laboratorio. A malha permite cenários didáticos; fechamento ou manutenção devem remover arestas incidentes apenas em uma cópia, sem alterar a rede nominal.

`construir_grafo` rejeita IDs inexistentes, distâncias negativas ou não finitas, laços e conexões duplicadas. Os testes verificam atributos, essenciais, simetria, matriz, entradas não alteradas e as rotas exemplificadas. Execute `python3 -m unittest discover -s tests -v` na raiz do repositório.
