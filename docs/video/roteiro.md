# Roteiro e Plano de Direção — Vídeo SIGIC (Aurora Siger)

- **Sistema:** Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia (**SIGIC**)
- **Projeto:** FIAP PBL — Fase 4 — Grupo 34 (*Capítulo 1: A Aurora Sustenta a Energia que Mantém a Colônia Viva*)
- **Issue de produção:** `#11` (edição em HyperFrames) · **Publicação:** `#9` (YouTube **Não listado** e `link_video.txt` para `#10`)
- **Apresentação (gravação):** Guilherme (`bkampdev`)
- **Coordenação e revisão do vídeo:** Gabriel (`ItsTheContext`)
- **Versão técnica validada (`main`):** `df353507f1d80d2f6e574f73f5fda78a814f883b` *(46 testes passando em Python 3.11 stdlib; saídas do terminal reproduzidas byte a byte)*
- **Versão enxuta só com falas (teleprompter/gravação):** [`docs/video/falas_gravacao.md`](falas_gravacao.md)
- **Formato alvo:** 16:9 · **1920×1080 (1080p)** · **30 fps** · MP4 (H.264 / AAC)
- **Duração alvo:** **4m20s (260 s)** · **Limite obrigatório:** **5m00s (300 s)** *(margem de segurança de 40 s)*

> **Regra de integridade deste roteiro:** todos os números, rotas, perdas estimadas e alertas abaixo foram validados diretamente na versão integrada `df353507f1d80d2f6e574f73f5fda78a814f883b` da branch `main` (46 testes aprovados e saída real do menu `python3 codigo_fonte.py` conferida byte a byte). As falas estão liberadas para gravação pelo apresentador; a montagem em HyperFrames (`video/`) aguardará o vídeo bruto da apresentação.

---

## 1. Mapa de Duração e Cobertura da Rubrica

| Bloco | Tema | Tempo | Duração | Palavras | O que cobre (Critérios `#9` e `#11`) |
| --- | --- | --- | --- | --- | --- |
| **01** | Abertura & Infraestrutura da Aurora Siger | 0:00–0:30 | 30 s | ~71 | Contexto da colônia, papel do SIGIC (smart grid) e os 8 módulos fixos |
| **02** | Estruturas de Dados & Modelagem do Grafo | 0:30–1:05 | 35 s | ~78 | Listas, tuplas, dicionários, 8 conexões (14 km), lista (`construir_grafo`) e matriz de adjacência, imutabilidade e coerência com `rede_colonia.pdf` |
| **03** | Exploração e Roteamento: BFS, DFS e Dijkstra | 1:05–1:42 | 37 s | ~84 | BFS em camadas, DFS em profundidade, 4 conexões críticas em cópia (destaque `controle–oxigenio`), Dijkstra (`3 km` nominal via `controle`, `5 km` via `habitat` sob falha) |
| **04** | Modelagem Matemática & Otimização de Perdas | 1:42–2:18 | 36 s | ~83 | Separação `km` vs. `kWh`, perdas sobre energia já alocada, `L(x) = a·x² + b·(D − x)²` com derivada e extremos, `80 kWh` nominais (`8,00` → `7,68 kWh`, economia ilustrativa de `4%`) |
| **05** | Sustentabilidade (ESG), Prioridades & Governança | 2:18–2:54 | 36 s | ~84 | Ambiental (perdas, armazenamento central `150 kWh`, redundância), Social (4 essenciais P1 = `50/80 kWh`, alerta de cobertura), Governança (revisão, log de decisão, intervenção humana, simulado vs. propostas) |
| **06** | Demonstração Real no Terminal (`python3 codigo_fonte.py`) | 2:54–4:05 | 71 s | ~173 | Execução real em `df353507`: opção `1` (rede, vizinhos e matriz), opção `2` (`medico`: atributos), opção `4` (`armazenamento` → `medico`, `3 km`), opção `5` (`falha` `5 km` / `19,2 kWh` e `escassez` `40/80 kWh` com alerta de cobertura de `oxigenio` e rota nominal preservada) |
| **07** | Fechamento & Consistência da Entrega | 4:05–4:20 | 15 s | ~29 | Síntese arquitetural verificável e encerramento do Grupo 34 |
| **Total** | | **0:00–4:20** | **260 s (4m20)** | **~602** | **Ritmo médio ~146 palavras/min + ~12 s de pausas de leitura de terminal e fechamento** |

---

## 2. Guia Prático de Gravação para o Guilherme (Liberado para Gravar)

### 2.1 Frente de gravação, captura e montagem

| Frente | Responsável | Status | O que entra |
| --- | --- | --- | --- |
| **Apresentação em vídeo (fala + câmera)** | Guilherme | **Liberado agora** | Gravação completa das falas dos **Blocos 01 a 07** (use [`docs/video/falas_gravacao.md`](falas_gravacao.md) para leitura limpa). Não é necessário mostrar tela. |
| **Captura real do terminal (`df353507`)** | Gabriel — Captura | **Sequência validada** | Gravação real em `1920×1080`, `30 fps`, rodando `python3 codigo_fonte.py` no commit `df353507f1d80d2f6e574f73f5fda78a814f883b` (`1`, `2 medico`, `4 armazenamento->medico`, `5 falha`, `5 escassez`, `0` + transcrição de referência com `3` e `5 nominal`). |
| **Mapa oficial e dados validados** | Projeto (`#2`, `#5`, `#6`, `#7`) | **Validado na `main` (`df353507`)** | `arquivos_auxiliares/dados.py`, `energia.py`, `cenarios.py`, `rede_colonia.pdf` e `docs/esg.md` (conferir legibilidade final das etiquetas da página 1 de `rede_colonia.pdf` antes de exibir miniatura). |
| **Edição, motion e render final MP4** | Gabriel — HyperFrames (`#11`) | **Aguardando bruto do apresentador** | Montagem modular em `video/`, verificação via CLI HyperFrames e entrega do MP4 revisado para `#9`. |

### 2.2 Especificações técnicas de câmera, enquadramento e áudio

- **Orientação e resolução:** horizontal **16:9**, **1920×1080 (1080p)**, **30 fps** (mesmo framerate do render HyperFrames, evitando travamento no seek).
- **Enquadramento:** plano médio-curto (cabeça e ombros, câmera na altura dos olhos).
  - **Posição recomendada no quadro:** corpo centralizado ou levemente deslocado para a **esquerda do quadro** (olhando para a lente), deixando respiro acima da cabeça (~10–15% do topo). Isso permite três composições limpas no HyperFrames sem cortar o apresentador:
    1. **Tela cheia com lower-third** (terço inferior limpo),
    2. **Tela dividida 50/50** (`960×1080` apresentador à esquerda + grafo/diagrama à direita),
    3. **Picture-in-Picture (PiP)** no canto superior direito (`460×258` px) durante o terminal.
- **Iluminação e fundo:** luz frontal suave (evitar janela forte atrás para não estourar o fundo), ambiente organizado e sem informações pessoais visíveis (senhas, documentos, notificações).
- **Áudio:**
  - Microfone próximo (lapela, USB ou celular a 20–30 cm), ambiente silencioso (sem ventilador/eco forte).
  - **Regra dos 2 segundos:** mantenha **2 segundos de silêncio** antes de começar a falar e **2 segundos de silêncio** após encerrar cada bloco (ajuda na redução de ruído e nos cortes limpos).
  - **Pausas entre blocos:** faça uma pausa calma de **1 a 2 segundos** entre um bloco e outro — você pode gravar tudo em um único arquivo contínuo **ou** um arquivo por bloco (`bloco01.mp4` ... `bloco07.mp4`). Gravar por bloco facilita refazer apenas um trecho se engasgar.
  - **Dicção dos termos técnicos:** *SI-GIC*, *Au-ro-ra Si-ger*, *smart grid*, *B-F-S*, *D-F-S*, *Dáikstra* (Dijkstra), *quilowatt-hora* (`kWh`), *Python* (`python3 codigo_fonte.py`).
  - **Sem pressa no Bloco 06:** fale as 4 frases curtas com uma pequena pausa (~1,5 s) entre 6A, 6B, 6C e 6D; no HyperFrames encaixaremos o tempo exato de leitura de cada resposta real do terminal.

> **Privacidade e repositório público:** **não** faça commit dos arquivos brutos de câmera no repositório público. Envie a gravação por canal privado/pasta local de produção conforme a Seção 6.

---

## 3. Roteiro Completo — Falas, Tempos, Enquadramento e Direção Visual

### Bloco 01 — Abertura & Infraestrutura da Aurora Siger
- **Tempo:** `0:00–0:30` (**30 s**) · **Enquadramento:** Tela cheia com lower-third → transição para card dos 8 módulos (split 50/50 à direita).
- **Movimento sustentado:** *Staged reveals* — cada módulo acende como nó no painel direito exatamente na palavra em que Guilherme o nomeia (nunca todos despejados juntos).
- **Áudio:** Voz principal limpa + cama musical sutil entrando no primeiro compasso forte (~0,14 sob a voz, se houver trilha aprovada) + *soft pop* discreto no surgimento dos módulos essenciais.

**Fala pronta (Guilherme):**
> "Olá! Somos o Grupo 34 e apresentamos o SIGIC — o Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia — feito em Python padrão para a Aurora Siger na Fase 4 da FIAP.
> A colônia tem oito módulos fixos: habitação, controle, armazenamento de energia, agricultura, laboratório, comunicação, suporte médico e produção de oxigênio.
> Como uma smart grid, o SIGIC integra armazenamento, monitoramento, reconfiguração de rotas e prioridades sob falha ou escassez."

**Notas de tela (HyperFrames):**
- `0:00–0:04`: Título conciso sobre scrim escuro (`SIGIC · Aurora Siger`, subtítulo `FIAP PBL — Fase 4 · Grupo 34`), estático após aterrissagem.
- `0:09–0:21`: Surgimento escalonado dos 8 nós com seus IDs fixos (`habitat`, `controle`, `armazenamento`, `agricultura`, `laboratorio`, `comunicacao`, `medico`, `oxigenio`), destacando `armazenamento` como reserva central (`150 kWh`) e os 4 essenciais P1 (`habitat`, `controle`, `medico`, `oxigenio`).
- `0:21–0:30`: Quatro indicadores curtos da smart grid (*Armazenamento*, *Monitoramento*, *Reconfiguração*, *Prioridades*) alinhados às palavras-âncora.

---

### Bloco 02 — Estruturas de Dados & Modelagem do Grafo
- **Tempo:** `0:30–1:05` (**35 s**) · **Enquadramento:** Split 50/50 (Guilherme à esquerda `960×1080`, diagrama evolutivo à direita `960×1080`).
- **Transição de entrada (`0:30`):** *Cut-the-curve* na direção dominante (**LEFT**), carregando os 8 nós já presentes no Bloco 01 para o palco do grafo.
- **Movimento sustentado:** *One diagram that grows* — os 8 nós ganham as 8 arestas não dirigidas ponderadas em `km` (total `14 km`) e se conectam às representações em memória (`list`, `tuple`, `dict`, `construir_grafo` e `matriz_adjacencia`).
- **Áudio:** Voz limpa + *soft key tick* na revelação do contrato `dict[str, dict[str, float]]`.

**Fala pronta (Guilherme):**
> "Usando só a biblioteca padrão do Python, listas guardam coleções, tuplas registram dados fixos e dicionários consultam cada módulo pelo ID.
> A malha nominal é um grafo não dirigido com oito conexões somando quatorze quilômetros, com peso único não negativo igual à distância em quilômetros.
> Da mesma base derivamos a lista de adjacência — por `construir_grafo` — e a matriz de adjacência.
> Todas as funções preservam a entrada original, mantendo o código coerente com o mapa em PDF."

**Notas de tela (HyperFrames):**
- `0:30–0:42`: Mapeamento visual limpo sem lista de bullets: três rótulos diretos conectados ao grafo (`list` → `ARESTAS`, `tuple` → `(origem, destino, km)`, `dict` → `MODULOS[id]`).
- `0:42–0:54`: As 8 conexões oficiais de `arquivos_auxiliares/dados.py` (`armazenamento–controle 1 km`, `controle–medico 2 km`, `armazenamento–habitat 2 km`, `habitat–medico 3 km`, `controle–comunicacao 1 km`, `controle–oxigenio 2 km`, `habitat–agricultura 2 km`, `agricultura–laboratorio 1 km`) desenham-se sem setas direcionais (soma `14 km`).
- `0:54–1:05`: Quadro de contrato técnico legível: `construir_grafo() -> dict[str, dict[str, float]]` + `matriz_adjacencia()` (`8×8`, `0` na diagonal, `—` para `None`) + selo `Entrada imutável` + referência visual a `rede_colonia.pdf` *(conferir versão final com IDs 100% legíveis ou exibir o inventário da página 2 / desenho vetorial derivado de `dados.py`)*.

---

### Bloco 03 — Exploração e Roteamento: BFS, DFS e Dijkstra
- **Tempo:** `1:05–1:42` (**37 s**) · **Enquadramento:** Split 50/50 (ou full-canvas com PiP se a malha precisar de mais área para animar camadas e rotas com clareza).
- **Transição de entrada (`1:05`):** *Cut-the-curve* (**LEFT**), mantendo o mesmo grafo como elemento portador contínuo.
- **Movimento sustentado:** *Animated sequences* — a mesma malha executa em sequência: (1) onda em camadas da BFS a partir de `armazenamento`, (2) trilha em profundidade da DFS (respeitando retorno pelo ramo visitado nas passagens `comunicacao → medico` e `laboratorio → oxigenio`), (3) corte simulado de uma aresta em cópia da rede destacando as 4 pontes e `controle–oxigenio`, e (4) realce de Dijkstra (`3 km` nominal vs. `5 km` em falha).
- **Áudio:** Voz limpa + marcação sonora sutil na detecção de `controle–oxigenio` e no fechamento da rota de Dijkstra (pico 1 quadro após a imagem).

**Fala pronta (Guilherme):**
> "Sobre essa malha, aplicamos três algoritmos.
> A BFS percorre a rede em camadas a partir do armazenamento; a DFS avança em profundidade para inspecionar ramos e conectividade.
> Removendo uma ligação por vez em uma cópia da rede, detectamos quatro conexões críticas — com destaque para `controle–oxigênio`, única ponte que isola um módulo essencial.
> Já Dijkstra calcula o menor caminho em quilômetros: do armazenamento ao suporte médico, são três quilômetros via controle, desviando para cinco quilômetros via habitação sob falha, sem alterar a rede nominal."

**Notas de tela (HyperFrames):**
- `1:05–1:14`: **BFS** — ordem verificada: `armazenamento → controle → habitat → comunicacao → medico → oxigenio → agricultura → laboratorio` (anéis por saltos).
- `1:14–1:21`: **DFS** — ordem de visita verificada: `armazenamento → controle → comunicacao → medico → habitat → agricultura → laboratorio → oxigenio`. *(Nota de animação: animar o backtracking real pelo ramo visitado — não desenhar aresta falsa entre `comunicacao` e `medico` ou entre `laboratorio` e `oxigenio`.)*
- `1:21–1:30`: **Conexões críticas (`conexoes_criticas`)** — a malha se duplica com selo `Cópia de cenário`; destacam-se as 4 pontes em relação ao `armazenamento`: `agricultura–habitat (2 km)`, `agricultura–laboratorio (1 km)`, `comunicacao–controle (1 km)` e em vermelho **`controle–oxigenio (2 km)` → isola `oxigenio (essencial)`**.
- `1:30–1:42`: **Dijkstra (`armazenamento` → `medico`)** — rota nominal **`armazenamento → controle → medico (3 km)`** e rota alternativa sob falha de `controle–medico`: **`armazenamento → habitat → medico (5 km)`**, com selo `Rede nominal preservada`.

---

### Bloco 04 — Modelagem Matemática & Otimização de Perdas
- **Tempo:** `1:42–2:18` (**36 s**) · **Enquadramento:** Split 50/50 (Guilherme à esquerda + gráfico/modelo à direita).
- **Transição de entrada (`1:42`):** *Cut-the-curve* (**LEFT**), separando visualmente o rótulo `km (Dijkstra)` do novo eixo `kWh (Perdas)` para reforçar que são indicadores distintos.
- **Movimento sustentado:** *Staged reveals* + curva convexa de `L(x) = a·x² + b·(D − x)²` animada até o ponto crítico `x* = bD/(a + b)`, seguida de pausa breve (*stillness before climax*, 0,4 s) antes de revelar a barra comparativa *Referência vs. Otimizado*.
- **Áudio:** Voz limpa; som sutil de aterrissagem quando o ponto de mínimo trava na curva.

**Fala pronta (Guilherme):**
> "Nossa modelagem separa dois indicadores: Dijkstra minimiza distância em quilômetros, enquanto o modelo energético estima perdas em quilowatt-hora por intervalo sobre a energia já alocada.
> Com dados sintéticos e coeficientes hipotéticos, derivamos a função de perda entre duas rotas independentes e avaliamos o ponto crítico e os extremos do domínio físico.
> Nos oitenta quilowatt-hora da operação nominal, a divisão ótima reduz a perda estimada de oito para sete vírgula sessenta e oito quilowatt-hora — economia ilustrativa de quatro por cento no modelo simulado."

**Notas de tela (HyperFrames):**
- `1:42–1:52`: Cartão comparativo direto em dois blocos: **Distância mínima (`km`, Dijkstra) ≠ Perda energética estimada (`kWh`, sobre energia já alocada)**.
- `1:52–2:04`: Fórmula exata de `arquivos_auxiliares/energia.py`: **`L(x) = 0,002·x² + 0,003·(D − x)²`** (`a = 0,002 /kWh`, `b = 0,003 /kWh`, coeficientes hipotéticos; `L'(x) = 2ax − 2b(D − x) = 0 ⇒ x* = bD/(a + b)` + checagem dos extremos do domínio `[max(0, D − C_B), min(D, C_A)]`).
- `2:04–2:18`: Curva e barras da execução nominal (`D = 80 kWh` alocados):
  - **Divisão de referência (40 / 40 kWh):** perda **`8,00 kWh`** *(eficiência ilustrativa `90,0%`)*
  - **Divisão ótima (48 / 32 kWh):** perda **`7,68 kWh`** *(eficiência ilustrativa `90,4%`)*
  - **Diferença:** **`-0,32 kWh` (`4%` da perda de referência)** · selo discreto `Modelo sintético ilustrativo · energia líquida = D − L`.
  - *(Nota editorial: não misturar no gráfico com o exemplo didático avulso de `D = 100 kWh` em `docs/energia.md`, onde a perda vai de `12,5` para `12,0 kWh`; ambos têm a mesma fórmula e redução relativa de `4%`, mas pertencem a entradas `D` distintas.)*

---

### Bloco 05 — Sustentabilidade (ESG), Prioridades & Governança
- **Tempo:** `2:18–2:54` (**36 s**) · **Enquadramento:** Tela cheia com cards flutuantes translúcidos escuros (ou split 50/50 com painel ESG à direita).
- **Transição de entrada (`2:18`):** *Cut-the-curve* (**LEFT**), levando o indicador de economia de perda (`-0,32 kWh / 4%`) diretamente para o pilar **E (Ambiental)**.
- **Movimento sustentado:** *Staged reveals* — três faixas horizontais de leitura rápida na cadência da fala (*Ambiental* → *Social / Prioridades* → *Governança*), sem blocos de texto corrido.
- **Áudio:** Voz limpa; cama musical mantém base estável preparando o mergulho para a demonstração ao vivo.

**Fala pronta (Guilherme):**
> "Essa engenharia se liga diretamente à sustentabilidade e à governança.
> No pilar ambiental, reduzir perdas estimadas, preservar o armazenamento central e planejar redundância combatem o desperdício.
> No social, prioridade numérica menor é atendida primeiro: os quatro módulos essenciais — habitação, suporte médico, oxigênio e controle — somam cinquenta dos oitenta quilowatt-hora e têm precedência, com alerta crítico quando falta cobertura.
> Na governança, propomos revisão de prioridades, registro dos motivos de decisão e intervenção humana obrigatória, separando o que é simulado do que são propostas."

**Notas de tela (HyperFrames):**
- `2:18–2:28`: **E — Ambiental:** `Perdas estimadas (kWh)` · `Armazenamento central (150 kWh + 22 kWh locais)` · `Redundância N-1 (prioridade: oxigenio)`.
- `2:28–2:41`: **S — Social & Prioridades:** selo `Prioridade menor = atendida primeiro` · **P1 Essenciais (`50,0 / 80,0 kWh` = `62,5%`):** `habitat (18)`, `oxigenio (15)`, `medico (9)`, `controle (8)` · `Alerta crítico se faltar cobertura`.
- `2:41–2:54`: **G — Governança (propostas operacionais):** quatro marcadores objetivos (`Revisão periódica de prioridades`, `Registro auditável de decisão`, `Intervenção humana obrigatória`, `Simulado ≠ Proposta`), alinhados a `docs/esg.md`.

---

### Bloco 06 — Demonstração Real no Terminal (`python3 codigo_fonte.py`)
- **Tempo:** `2:54–4:05` (**71 s**) · **Enquadramento:** **Terminal real em foco principal (~88–92% da tela, 100% legível)** + Guilherme em **PiP compacto** no canto superior direito (`x=1432, y=28, 460×258` px) que recolhe suavemente para fora ou reduz altura caso uma linha longa de alerta nos cenários ocupe a largura superior direita.
- **Transição de entrada (`2:54`) — Elo Visual Grafo → Terminal:**
  - **Vetor reservado `Z-forward` (zoom-through):** a linha luminosa da rota `armazenamento → controle → medico (3 km)` atravessa o corte e **se acopla à barra de cabeçalho do terminal real** (breadcrumb discreto no topo), enquanto o quadro de Guilherme reduz em movimento contínuo para o PiP.
  - **Legibilidade acima de tudo:** a janela do terminal permanece plana e estável em foco (sem rotação 3D exagerada, sem desfoque sobre texto e sem cortes abruptos). Cada saída ganha **0,4–0,75 s de pausa limpa** e destaque sutil apenas na linha relevante.
- **Movimento sustentado:** *Sequenced UI life* + *Camera with intent* (zoom suave `1,0× → 1,12×` sobre a região de saída apenas quando necessário para leitura em 1080p, retornando ao plano aberto antes da próxima opção).
- **Áudio:** Voz limpa; som discreto de *key tick* / *enter* somente na execução do comando real (ou voz limpa sem SFX se já estiver bem preenchido).

**Falas prontas (Guilherme) — gravar com ~1,5 s de pausa entre 6A, 6B, 6C e 6D:**

- **6A — Execução e Rede (`2:54–3:07` · 13 s):**
  > "Agora vemos o SIGIC rodando com `python3 codigo_fonte.py`. A opção um exibe os oito módulos, as oito conexões em quilômetros — mostrando os vizinhos diretos de cada ponto — e a matriz de adjacência."
  *(Pausa de 1,5 s — terminal executa `python3 codigo_fonte.py` e seleciona `1`: exibe `Rede: 8 módulos e 8 conexões (km).`, a lista de adjacência com destaque em `medico: controle: 2 km, habitat: 3 km`, e a `Matriz de adjacência: 8 x 8`.)*

- **6B — Consulta de Módulo (`3:07–3:19` · 12 s):**
  > "Na opção dois, consultamos o módulo `medico` pelo ID. A tela exibe seus atributos: nome, consumo de nove quilowatt-hora, prioridade um, capacidade local, comunicação, status ativo e classificação como essencial."
  *(Pausa de 1,5 s — terminal seleciona `2` → `medico`: exibe exatamente os 7 campos reais `nome: Suporte médico`, `consumo_kwh: 9.0`, `prioridade: 1`, `capacidade_kwh: 4.0`, `comunicacao: True`, `status: ativo`, `essencial: True`. Nota factual: os vizinhos diretos já foram exibidos na opção `1`.)*

- **6C — Dijkstra: `armazenamento` → `medico` (`3:19–3:34` · 15 s):**
  > "Na opção quatro, rodamos Dijkstra do armazenamento ao suporte médico. O terminal exibe a rota nominal via controle com três quilômetros; ao lado, comparamos com a alternativa de cinco quilômetros."
  *(Pausa de 2 s — terminal seleciona `4` → `armazenamento` → `medico` e imprime `Rota: armazenamento -> controle -> medico | distância: 3 km`. Em painel/gráfico lateral separado no HyperFrames — fora do texto do terminal — exibimos o comparativo `3 km (via controle)` vs. `5 km (via habitat)` enquanto a barra-elo do topo acende a rota nominal.)*

- **6D — Cenários Operacionais: Falha e Escassez (`3:34–4:05` · 31 s):**
  > "Por fim, na opção cinco, simulamos falha e escassez em cópia da rede. Na falha de `controle–medico`, o sistema desvia por habitação em cinco quilômetros, com perda estimada de dezenove vírgula dois quilowatt-hora. Na escassez, com quarenta quilowatt-hora disponíveis para oitenta de demanda, controle, habitação e médico recebem trinta e cinco quilowatt-hora; o oxigênio segue conectado, mas gera alerta crítico por falta de cobertura energética, suspendendo quatro cargas não essenciais enquanto a rota nominal de três quilômetros segue intacta."
  *(Pausa de 2,5 s — terminal executa em sequência `5` → `falha` e `5` → `escassez`:*
  - *Em `falha`: destacar `rota_medico: (['armazenamento', 'habitat', 'medico'], 5.0)`, `modulos_sem_acesso: []`, `perdas_kwh: 19.2 kWh` e o alerta de eficiência ilustrativa de `76%`.*
  - *Em `escassez`: destacar `rota_medico: (['armazenamento', 'controle', 'medico'], 3.0)` (prova visual de que a topologia nominal não foi alterada pela falha anterior), `modulos_sem_acesso: []` (`oxigenio` continua conectado), `energia_disponivel_kwh: 40.0 kWh`, `demanda_kwh: 80.0 kWh`, `perdas_kwh: 1.47 kWh`, `modulos_atendidos: ['controle', 'habitat', 'medico']` (`35 kWh`), `modulos_impactados: ['oxigenio', 'armazenamento', 'comunicacao', 'agricultura', 'laboratorio']` e o `ALERTA CRÍTICO: falta de cobertura energética para o módulo essencial oxigenio (demanda de 15 kWh).`)*

---

### Bloco 07 — Fechamento & Consistência da Entrega
- **Tempo:** `4:05–4:20` (**15 s**) · **Enquadramento:** Retorno suave de Guilherme para tela cheia (ou split final com o selo do SIGIC) → cartão final limpo com hold estático de **2 s**.
- **Transição de entrada (`4:05`):** **Vetor reservado `Upward` (elevação)** — o resultado validado do terminal sobe e se consolida na síntese final do sistema.
- **Movimento sustentado:** *Staged reveals* curto → aterrissagem limpa + *hold* final imóvel de 2,0 s (sem animação ociosa).
- **Áudio:** Voz limpa + resolução da cama musical em tempo forte com *fade-out* limpo até `4:20`.

**Fala pronta (Guilherme):**
> "Assim, o SIGIC une grafo, algoritmos, otimização energética e governança em uma base verificável — integrando código, mapa e simulações.
> Muito obrigado por assistir à apresentação do Grupo 34!"

**Notas de tela (HyperFrames):**
- `4:05–4:14`: Retorno ao apresentador + faixa limpa com os 4 pilares integrados (`Código Python` · `Mapa PDF` · `Simulações` · `ESG & Governança`).
- `4:14–4:20`: Cartão final enxuto (`SIGIC · Aurora Siger`, `FIAP PBL — Fase 4 · Grupo 34`), estático nos últimos 2 segundos.

---

## 4. Direção em HyperFrames (Plano Técnico para `video/`)

Esta seção registra as decisões técnicas que guiarão a montagem em `video/` assim que o vídeo bruto da apresentação chegar (seguindo o contrato das skills `hyperframes`, `hyperframes-cli`, `hyperframes-registry` e `media-use`):

### 4.1 Contrato de Render e Arquitetura do Projeto

- **Resolução e taxa:** `1920×1080`, `30 fps`, duração cravada em `data-duration` igual ao corte real da voz (alvo `~260 s`, teto absoluto `300 s`).
- **Estrutura de arquivos prevista na montagem:**
  - `video/index.html` — composição raiz (somente hosts de cena, vídeos/capturas e faixas `<audio>` com `id` explícito; variáveis de marca e textos em `data-var-text` / CSS vars).
  - `video/compositions/scene-01-abertura.html` ... `video/compositions/scene-07-fechamento.html` — uma sub-composição por bloco (mantendo a edição limpa e modular no HyperFrames).
  - `video/SPEC.md` — especificação quadro a quadro sincronizada com o tempo real da gravação do Guilherme.
  - `video/assets/` — mídia local de trabalho (com mídias brutas/grandes fora do Git público).
- **Zonas seguras:** todo elemento gráfico dentro dos **90% action-safe**; títulos, legendas e linhas críticas do terminal dentro dos **80% title-safe**.
- **Regras de contrato HyperFrames:**
  - Nenhuma mutação de `display`/`visibility`/`autoAlpha` diretamente em `.clip` (sempre animar elemento filho).
  - Nenhuma animação via `left`/`top`/`width`/`height` (somente transforms GPU via GSAP com timelines pausadas registradas em `window.__timelines["<id>"]`).
  - Mídias `<video>` re-encodadas com `-g 30` (keyframe a cada 1 s) para seek preciso frame a frame; faixas de áudio separadas com `<audio id="...">` normalizadas para **-16 a -14 LUFS** e **≤ -1 dBTP**.

### 4.2 Continuidade Visual Planejada entre Cortes (Vector Ledger)

| Corte | Tempo est. | Saída → Entrada | Vetor | Técnica | Elemento Portador (*Carrier*) |
| --- | --- | --- | --- | --- | --- |
| S1→S2 | `0:30` | Bloco 01 → Bloco 02 | **LEFT** (corrente) | `cut-the-curve` | Os 8 nós da colônia deslizando para o palco do grafo |
| S2→S3 | `1:05` | Bloco 02 → Bloco 03 | **LEFT** (corrente) | `cut-the-curve` | O grafo ponderado em `km` permanece no quadro e inicia BFS |
| S3→S4 | `1:42` | Bloco 03 → Bloco 04 | **LEFT** (corrente) | `cut-the-curve` | Rótulo de custo `3 km` se desdobra em `km` vs. eixo `kWh` |
| S4→S5 | `2:18` | Bloco 04 → Bloco 05 | **LEFT** (corrente) | `cut-the-curve` | Economia ilustrativa (`-0,32 kWh / 4%`) alimenta o pilar Ambiental (E) |
| S5→S6 | `2:54` | Bloco 05 → Bloco 06 | **Z-forward** (reservado) | `zoom-through` / morph | **Rota `armazenamento → controle → medico (3 km)` atravessa o corte e vira barra-elo no topo do terminal real** |
| S6→S7 | `4:05` | Bloco 06 → Bloco 07 | **Upward** (reservado) | `cut-the-curve` (Y+) | Saída validada do terminal eleva-se para o fechamento integrado |

- **Anti-padrões banidos:** zero crossfades entre cenas, zero *idle wobble* (`float`/`breathe`/`pulse`), zero `bounce.out`/`elastic.out`, zero troca de direção sem causa visível e zero títulos se mexendo após aterrissar.

---

## 5. Guia de Captura do Terminal Real (Validado no SHA `df353507`)

Especificação fechada em alinhamento com a frente de Captura para que o Bloco 06 fique cristalino em 1080p:

1. **Versão exata do código:** commit `df353507f1d80d2f6e574f73f5fda78a814f883b` da branch `main` (46 testes aprovados, `LC_ALL=C.UTF-8`).
2. **Ambiente limpo e área livre para PiP:**
   - Janela/captura em **1920×1080**, **30 fps**, H.264/MP4 (`-g 30` na preparação para HyperFrames), tema escuro de alto contraste (fundo `#0B101B` ou similar, texto branco/cinza claro), **fonte monospace 18–22 pt** com quebra de linha ativa (os alertas da opção `5` vêm em linha lógica única e não podem ser cortados na borda direita).
   - **Margem para PiP:** reservar o canto superior direito (`460×258` px em `x=1432, y=28`, ~24% superior direita) ou usar padding interno de `~48 px` nas bordas e largura de texto controlada, mantendo as linhas principais dentro da zona segura de 80% (`x ∈ [192, 1728]`, `y ∈ [108, 972]`). Nos cenários (`falha` e `escassez`), o PiP recolhe se o bloco de alertas ocupar o topo direito.
   - **Privacidade no prompt:** `export PS1='$ '` executando `python3 codigo_fonte.py` a partir da pasta do código, sem expor usuário ou caminhos pessoais.
3. **Sequência validada para o Bloco 06 (gravação contínua com ~2–2,5 s de respiro após cada saída, ou clipes individuais `T1`–`T5`):**
   - **Tomada T1 — Menu e Rede (`1`):** executar `python3 codigo_fonte.py`, selecionar `1` → mostra `Rede: 8 módulos e 8 conexões (km).`, a lista de vizinhos (destacando `medico: controle: 2 km, habitat: 3 km`) e a `Matriz de adjacência: 8 x 8`. Aguardar 2 s.
   - **Tomada T2 — Consulta de Módulo (`2` → `medico`):** selecionar `2`, informar `medico` → mostra os 7 atributos (`nome`, `consumo_kwh: 9.0`, `prioridade: 1`, `capacidade_kwh: 4.0`, `comunicacao: True`, `status: ativo`, `essencial: True`). Aguardar 2 s.
   - **Tomada T3 — Caminho Mínimo (`4` → `armazenamento` → `medico`):** selecionar `4`, origem `armazenamento`, destino `medico` → mostra `Rota: armazenamento -> controle -> medico | distância: 3 km`. Aguardar 2,5 s. *(A comparação `3 km` vs. `5 km` entra em gráfico lateral no HyperFrames.)*
   - **Tomada T4 — Cenário de Falha (`5` → `falha`):** selecionar `5`, informar `falha` → mostra `Falha (ligação controle-medico)`, `rota_medico: (['armazenamento', 'habitat', 'medico'], 5.0)`, `modulos_sem_acesso: []`, `perdas_kwh: 19.2 kWh` e alertas de desvio e eficiência ilustrativa de `76%`. Aguardar 2,5 s.
   - **Tomada T5 — Cenário de Escassez (`5` → `escassez`) + Saída (`0`):** selecionar `5`, informar `escassez` → mostra `rota_medico: (['armazenamento', 'controle', 'medico'], 3.0)` (confirmando topologia nominal preservada), `modulos_sem_acesso: []` (`oxigenio` conectado), `energia_disponivel_kwh: 40.0 kWh`, `demanda_kwh: 80.0 kWh`, `perdas_kwh: 1.47 kWh`, `modulos_atendidos: ['controle', 'habitat', 'medico']` (`35 kWh`), `modulos_impactados` (5 módulos) e o `ALERTA CRÍTICO: falta de cobertura energética para o módulo essencial oxigenio (demanda de 15 kWh).`. Aguardar 2,5 s e encerrar com `0` (`Encerrando SIGIC.`).
4. **Transcrição completa de referência (opcional para B-roll nos Blocos 03 e 04):** inclui também a opção `3` (`armazenamento`, mostrando BFS, DFS e `controle — oxigenio: oxigenio (essencial)`) e a opção `5` → `nominal` (`perdas_kwh: 7.68 kWh` vs. `8.0 kWh`), já verificadas no mesmo commit `df353507f1d80d2f6e574f73f5fda78a814f883b`.

---

## 6. Mídias e Insumos Necessários para a Etapa de Montagem (`video/`)

> **Atenção:** a edição final em HyperFrames **não** usará mídia simulada nem números inventados. Os arquivos abaixo ficarão localmente em `video/assets/` (fora do Git público quando forem brutos de câmera ou vídeos pesados):

| # | Arquivo / Insumo esperado | Origem | Status | Observações |
| --- | --- | --- | --- | --- |
| 1 | Gravação do apresentador (`guilherme_apresentacao.mp4` ou `bloco01.mp4`…`bloco07.mp4`) | Guilherme (com base em `docs/video/falas_gravacao.md`) | **Aguardando bruto** | 16:9, 1080p, 30 fps, áudio limpo, 2 s de silêncio nas pontas. Enviar fora do repo público. |
| 2 | Captura real do terminal (`terminal_sigic_demo.mp4` ou `T1`…`T5`) | Frente Captura (`df353507`) | **Sequência validada** | 16:9, 1080p, 30 fps, H.264/MP4, `python3 codigo_fonte.py`, `PS1='$ '`, fonte 18–22 pt. |
| 3 | Saídas reais de texto / log da mesma execução (`df353507`) | `main` (`df353507f1d80d2f6e574f73f5fda78a814f883b`) | **Validado** | 46 testes aprovados e saída real reproduzida byte a byte. |
| 4 | Mapa ponderado final (`rede_colonia.pdf`) | `#6` (Davi) | **Validado (revisão de etiquetas em andamento)** | Confirmar versão final sem sobreposição de IDs na página 1 antes de exibir miniatura no Bloco 02. |
| 5 | Resumo ESG / Governança fechado (`docs/esg.md`) | `#7` (Lorenzo) | **Alinhado** | Alinhado nos rótulos de P1 (`50/80 kWh`), prioridades e governança do Bloco 05. |
| 6 | Trilha sonora instrumental neutra (livre de direitos) | Opcional / local | **Opcional** | Volume ~0,14 sob a voz; se não houver trilha aprovada, entregar com voz limpa e marcações pontuais. |

---

## 7. Checklist de Validação Antes da Entrega para `#9` (Etapa Seguinte)

- [x] **Coerência de versão (roteiro):** números, rotas, perdas e alertas validados diretamente no commit `df353507f1d80d2f6e574f73f5fda78a814f883b` da `main` (46 testes aprovados).
- [ ] **Coerência de versão (vídeo final):** gravação do apresentador e captura real de terminal montadas sobre o mesmo commit final entregue em `#10`.
- [ ] **Cobertura completa:** infraestrutura (8 módulos), estruturas e grafo, BFS/DFS/conexões críticas/Dijkstra, modelagem matemática (`km` ≠ `kWh`), ESG/prioridades/governança e demonstração real no terminal.
- [ ] **Verificação HyperFrames:** `npx hyperframes check --json` sem erros, `npx hyperframes snapshot --review` inspecionado (legibilidade do terminal, ausência de sobreposição com PiP e zonas seguras 90%/80%).
- [ ] **Áudio e duração:** verificado via `npx hyperframes audio <video.mp4> --json` (loudness `-16` a `-14 LUFS`, pico `≤ -1 dBTP`, sem clipping) e duração final **≤ 5:00** (alvo `~4:20`).
- [ ] **Privacidade:** nenhum dado pessoal, bruto de câmera, chave ou link não listado exposto no repositório público.
- [ ] **Handover para `#9`:** MP4 final + notas de conferência entregues para publicação como **Não listado** no YouTube e geração de `link_video.txt` para `#10`.
