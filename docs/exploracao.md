# Exploração e conectividade

As funções de `arquivos_auxiliares.exploracao` recebem o grafo não dirigido
`dict[str, dict[str, float]]` produzido por `construir_grafo`: cada conexão
aparece nos dois sentidos com a mesma distância não negativa em km. As buscas
consideram apenas a existência da conexão, não o peso. O grafo recebido não é
alterado. Os dados dos testes são didáticos e não representam a topologia final.

- `bfs(grafo, origem)` retorna IDs por camadas, a partir da origem.
- `dfs(grafo, origem)` retorna IDs em profundidade.
- `conexoes_criticas(grafo, origem='armazenamento')` retorna tuplas
  `(a, b, ids_perdidos)` para cada conexão cuja retirada isola algum módulo
  que era alcançável antes. A conexão é testada uma vez em uma cópia;
  módulos já desconectados não são contados como novas perdas.

Os vizinhos são visitados em ordem alfabética de ID; arestas e listas de perdas
seguem a mesma ordem. As três funções lançam `ValueError` para origem ausente,
incluindo grafo vazio. Um módulo isolado válido retorna somente ele nas buscas
e não produz conexões críticas.

Para o menu, apresente a lista de perdas e destaque os IDs essenciais
`habitat`, `medico` e `oxigenio`, além de `controle` quando os dados o
classificarem como essencial. A lista vazia significa que nenhuma retirada
individual testada reduz o alcance da origem, não que todos os módulos já
estejam conectados. BFS/DFS não calculam menor distância nem perda energética.

## Evidência reproduzível

Execute `python3 -m unittest discover -s tests -v`. A rede de teste contém um
triângulo redundante entre armazenamento, controle e habitat; as ligações
habitat–medico e medico–oxigenio são críticas, enquanto laboratório começa
isolado. Há também uma rede separada que diferencia a ordem de BFS da de DFS,
e verificações de origem inválida e preservação da entrada.
