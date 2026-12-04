# SIGIC · Roteiro final para gravação

Grupo 34 · FIAP PBL Fase 4

**Câmera:** horizontal, 1080p a 30 fps se disponível. Grave as falas em uma tomada contínua ou de 01 a 07, com dois segundos de silêncio antes e depois de cada bloco. No bloco 06, faça uma pausa entre as falas A a E para encaixar o terminal.

**Referência técnica:** execução real do SIGIC na `main`, commit `df353507f1d80d2f6e574f73f5fda78a814f883b`. As indicações em itálico são para a edição.

## 01 · A Aurora Siger

Olá! Somos o Grupo 34. Nosso projeto é o SIGIC, Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia, desenvolvido em Python para a Fase 4 da FIAP.

A Aurora Siger tem oito módulos: habitação, centro de controle, armazenamento de energia, agricultura, laboratório, comunicação, suporte médico e produção de oxigênio. Simulamos como esses módulos se conectam e como a distribuição de energia muda quando uma ligação falha ou a energia fica escassa.

## 02 · Grafo e estruturas de dados

Cada módulo é um vértice do grafo. As oito ligações são bidirecionais, e o peso de cada uma é sua distância em quilômetros. Os quatro módulos do núcleo formam um anel, que oferece dois caminhos entre o armazenamento e o suporte médico.

Em Python, guardamos as conexões em uma lista de tuplas. Cada tupla reúne dois módulos e a distância entre eles. Os dicionários organizam os atributos e as adjacências por identificador. Da mesma base, geramos a matriz de adjacência para consultar as ligações entre pares de módulos.

## 03 · Buscas e caminhos mínimos

A busca em largura, ou BFS, visita os módulos por camadas. A busca em profundidade, ou DFS, percorre um ramo antes de voltar e explorar outro.

Para achar conexões críticas, retiramos uma ligação por vez em uma cópia da rede e verificamos quais módulos deixam de ser alcançáveis. Encontramos quatro conexões críticas. Se a ligação do centro de controle com a produção de oxigênio cair, o oxigênio fica isolado do armazenamento.

Já o algoritmo de Dijkstra usa os pesos das ligações para encontrar a rota de menor distância.

## 04 · Perdas de energia

No modelo energético, dividimos uma quantidade de energia entre duas rotas disponíveis. A perda total é a soma das perdas quadráticas nas duas rotas. Aplicamos a derivada e comparamos o ponto de mínimo com os limites de capacidade.

No cenário nominal, a distribuição de oitenta quilowatts-hora em partes iguais teria uma perda estimada de oito. Ao dividir em quarenta e oito e trinta e dois, a estimativa cai para sete vírgula sessenta e oito quilowatts-hora. Essa redução é um resultado da simulação, com coeficientes hipotéticos.

*Em tela: L(x) = a·x² + b·(D − x)². D = 80 kWh, a = 0,002/kWh e b = 0,003/kWh. Exibir 8,00 → 7,68 kWh.*

## 05 · Sustentabilidade e governança

Reduzir perdas ajuda a aproveitar a energia armazenada. A análise de conexões críticas também orienta a expansão. Uma segunda ligação para a produção de oxigênio reduziria sua dependência do centro de controle.

Em escassez, o sistema prioriza os módulos essenciais e sinaliza quando a energia não cobre uma dessas cargas. Propomos que o operador revise os alertas, registre o motivo das decisões e acione o plano de contingência quando houver risco ao suporte à vida.

## 06 · Demonstração no terminal

**A.** Aqui está o SIGIC rodando em Python. No menu, podemos visualizar a rede e a matriz de adjacência.

**B.** Ao consultar o suporte médico, vemos que ele consome nove quilowatts-hora por intervalo e tem prioridade um.

**C.** Na opção de conectividade, aparecem a BFS, a DFS e as quatro conexões críticas. Essa ligação aqui, entre controle e oxigênio, isola um módulo essencial se for interrompida.

**D.** Do armazenamento até o suporte médico, Dijkstra encontra três quilômetros via centro de controle. Na simulação de falha dessa ligação com o suporte médico, a rota alternativa passa pela habitação e mede cinco quilômetros.

**E.** Agora simulamos escassez, com quarenta quilowatts-hora disponíveis e uma demanda de oitenta. A produção de oxigênio continua conectada, mas fica sem cobertura energética. É isso que o alerta crítico mostra na tela.

## 07 · Fechamento

Com o SIGIC, conseguimos ver onde a rede tem redundância, onde uma falha pode isolar um módulo e quais decisões de energia exigem intervenção. Obrigado por assistir à apresentação do Grupo 34!

---

A edição inclui a captura real do terminal e o mapa da rede. Grave apenas as falas com a câmera.
