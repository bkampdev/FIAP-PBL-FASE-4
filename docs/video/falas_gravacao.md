# Falas Prontas para Gravação — Vídeo SIGIC (Aurora Siger)

- **Apresentação:** Guilherme (`bkampdev`) · **Grupo 34** · FIAP PBL — Fase 4
- **Versão técnica validada (`main`):** `df353507f1d80d2f6e574f73f5fda78a814f883b`
- **Duração alvo:** **4m20s** *(limite máximo obrigatório: 5m00s · ~602 palavras)*
- **Formato:** 16:9 · 1080p · 30 fps · **2 segundos de silêncio** antes de iniciar e ao encerrar cada bloco · pausa calma de **1 a 2 segundos** entre blocos
- **Roteiro técnico completo:** [`docs/video/roteiro.md`](roteiro.md)

---

## Bloco 01 — Abertura e Infraestrutura *(0:00–0:30)*

> Olá! Somos o Grupo 34 e apresentamos o SIGIC — o Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia — feito em Python padrão para a Aurora Siger na Fase 4 da FIAP.
>
> A colônia tem oito módulos fixos: habitação, controle, armazenamento de energia, agricultura, laboratório, comunicação, suporte médico e produção de oxigênio.
>
> Como uma smart grid, o SIGIC integra armazenamento, monitoramento, reconfiguração de rotas e prioridades sob falha ou escassez.

---

## Bloco 02 — Estruturas de Dados e Grafo *(0:30–1:05)*

> Usando só a biblioteca padrão do Python, listas guardam coleções, tuplas registram dados fixos e dicionários consultam cada módulo pelo ID.
>
> A malha nominal é um grafo não dirigido com oito conexões somando quatorze quilômetros, com peso único não negativo igual à distância em quilômetros.
>
> Da mesma base derivamos a lista de adjacência — por `construir_grafo` — e a matriz de adjacência.
>
> Todas as funções preservam a entrada original, mantendo o código coerente com o mapa em PDF.

---

## Bloco 03 — Exploração e Roteamento: BFS, DFS e Dijkstra *(1:05–1:42)*

> Sobre essa malha, aplicamos três algoritmos.
>
> A BFS percorre a rede em camadas a partir do armazenamento; a DFS avança em profundidade para inspecionar ramos e conectividade.
>
> Removendo uma ligação por vez em uma cópia da rede, detectamos quatro conexões críticas — com destaque para `controle–oxigênio`, única ponte que isola um módulo essencial.
>
> Já Dijkstra calcula o menor caminho em quilômetros: do armazenamento ao suporte médico, são três quilômetros via controle, desviando para cinco quilômetros via habitação sob falha, sem alterar a rede nominal.

---

## Bloco 04 — Modelagem Matemática e Perdas *(1:42–2:18)*

> Nossa modelagem separa dois indicadores: Dijkstra minimiza distância em quilômetros, enquanto o modelo energético estima perdas em quilowatt-hora por intervalo sobre a energia já alocada.
>
> Com dados sintéticos e coeficientes hipotéticos, derivamos a função de perda entre duas rotas independentes e avaliamos o ponto crítico e os extremos do domínio físico.
>
> Nos oitenta quilowatt-hora da operação nominal, a divisão ótima reduz a perda estimada de oito para sete vírgula sessenta e oito quilowatt-hora — economia ilustrativa de quatro por cento no modelo simulado.

---

## Bloco 05 — Sustentabilidade (ESG), Prioridades e Governança *(2:18–2:54)*

> Essa engenharia se liga diretamente à sustentabilidade e à governança.
>
> No pilar ambiental, reduzir perdas estimadas, preservar o armazenamento central e planejar redundância combatem o desperdício.
>
> No social, prioridade numérica menor é atendida primeiro: os quatro módulos essenciais — habitação, suporte médico, oxigênio e controle — somam cinquenta dos oitenta quilowatt-hora e têm precedência, com alerta crítico quando falta cobertura.
>
> Na governança, propomos revisão de prioridades, registro dos motivos de decisão e intervenção humana obrigatória, separando o que é simulado do que são propostas.

---

## Bloco 06 — Demonstração Real no Terminal *(2:54–4:05)*

*(Fazer uma pausa calma de ~1,5 segundo entre 6A, 6B, 6C e 6D.)*

### 6A — Execução e Rede *(2:54–3:07)*

> Agora vemos o SIGIC rodando com `python3 codigo_fonte.py`. A opção um exibe os oito módulos, as oito conexões em quilômetros — mostrando os vizinhos diretos de cada ponto — e a matriz de adjacência.

### 6B — Consulta de Módulo *(3:07–3:19)*

> Na opção dois, consultamos o módulo `medico` pelo ID. A tela exibe seus atributos: nome, consumo de nove quilowatt-hora, prioridade um, capacidade local, comunicação, status ativo e classificação como essencial.

### 6C — Dijkstra: `armazenamento` → `medico` *(3:19–3:34)*

> Na opção quatro, rodamos Dijkstra do armazenamento ao suporte médico. O terminal exibe a rota nominal via controle com três quilômetros; ao lado, comparamos com a alternativa de cinco quilômetros.

### 6D — Cenários: Falha e Escassez *(3:34–4:05)*

> Por fim, na opção cinco, simulamos falha e escassez em cópia da rede. Na falha de `controle–medico`, o sistema desvia por habitação em cinco quilômetros, com perda estimada de dezenove vírgula dois quilowatt-hora. Na escassez, com quarenta quilowatt-hora disponíveis para oitenta de demanda, controle, habitação e médico recebem trinta e cinco quilowatt-hora; o oxigênio segue conectado, mas gera alerta crítico por falta de cobertura energética, suspendendo quatro cargas não essenciais enquanto a rota nominal de três quilômetros segue intacta.

---

## Bloco 07 — Fechamento *(4:05–4:20)*

> Assim, o SIGIC une grafo, algoritmos, otimização energética e governança em uma base verificável — integrando código, mapa e simulações.
>
> Muito obrigado por assistir à apresentação do Grupo 34!
