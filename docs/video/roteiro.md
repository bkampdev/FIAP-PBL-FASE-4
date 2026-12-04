# Roteiro e Plano de Direção — Vídeo SIGIC (Aurora Siger)

- **Sistema:** Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia (**SIGIC**)
- **Projeto:** FIAP PBL — Fase 4 — Grupo 34 (*Capítulo 1: A Aurora Sustenta a Energia que Mantém a Colônia Viva*)
- **Issue de produção:** `#11` (edição em HyperFrames) · **Publicação:** `#9` (YouTube **Não listado** e `link_video.txt` para `#10`)
- **Apresentação (gravação):** Guilherme (`bkampdev`)
- **Coordenação e revisão do vídeo:** Gabriel (`ItsTheContext`)
- **Formato alvo:** 16:9 · **1920×1080 (1080p)** · **30 fps** · MP4 (H.264 / AAC)
- **Duração alvo:** **4m20s (260 s)** · **Limite obrigatório:** **5m00s (300 s)** *(margem de segurança de 40 s)*

> **Regra de integridade deste roteiro:** todas as falas abaixo são graváveis **imediatamente** usando apenas o contrato fechado do Grupo 34, **sem inventar números, distâncias, perdas ou resultados ainda pendentes**. Os valores exatos, rotas reconstruídas e saídas do terminal entrarão a partir das capturas reais da versão integrada de `#1`, `#4` e `#8` (alinhadas a `#2`, `#3`, `#5`, `#6` e `#7`).

---

## 1. Mapa de Duração e Cobertura da Rubrica

| Bloco | Tema | Tempo | Duração | Palavras | O que cobre (Critérios `#9` e `#11`) |
| --- | --- | --- | --- | --- | --- |
| **01** | Abertura & Infraestrutura da Aurora Siger | 0:00–0:35 | 35 s | ~82 | Contexto da colônia, papel do SIGIC (smart grid) e os 8 módulos fixos |
| **02** | Estruturas de Dados & Modelagem do Grafo | 0:35–1:15 | 40 s | ~93 | Listas, tuplas, dicionários, lista/matriz de adjacência, `construir_grafo`, grafo não dirigido em km, imutabilidade e coerência com `rede_colonia.pdf` |
| **03** | Exploração e Roteamento: BFS, DFS e Dijkstra | 1:15–1:55 | 40 s | ~98 | BFS por camadas, DFS em profundidade, conexões críticas em cópia da rede, Dijkstra em km (`armazenamento` → `medico`) e recálculo sob falha quando houver rota alternativa |
| **04** | Modelagem Matemática & Otimização de Perdas | 1:55–2:30 | 35 s | ~84 | Separação km vs. kWh, unidade única (kWh), cálculo diferencial (derivada, candidatos internos e extremos do domínio), redução observada no modelo simulado (referência vs. otimizado) |
| **05** | Sustentabilidade (ESG), Prioridades & Governança | 2:30–3:05 | 35 s | ~92 | Ambiental (perdas, armazenamento, redundância), Social (prioridade menor primeiro; priorização de essenciais e alerta quando faltar cobertura), Governança (procedimentos propostos, simulação vs. propostas) |
| **06** | Demonstração Real no Terminal (`python3 codigo_fonte.py`) | 3:05–4:05 | 60 s | ~120 | Execução real em Python 3.11 padrão: menu/rede, consulta de módulo, Dijkstra `armazenamento` → `medico` (rota e distância no terminal + comparação em gráfico separado) e cenário operacional em cópia da rede |
| **07** | Fechamento & Consistência da Entrega | 4:05–4:20 | 15 s | ~30 | Síntese arquitetural em uma ideia central e encerramento do Grupo 34 |
| **Total** | | **0:00–4:20** | **260 s (4m20)** | **~599** | **Ritmo médio ~145 palavras/min + ~12 s de pausas de leitura de terminal e fechamento** |

---

## 2. Guia Prático de Gravação para o Guilherme (Gravar Já)

### 2.1 O que Guilherme grava agora vs. o que será capturado do projeto

| Frente | Responsável | Quando | O que entra |
| --- | --- | --- | --- |
| **Apresentação em vídeo (fala + câmera)** | Guilherme | **Agora (desbloqueado)** | Gravação completa das falas dos **Blocos 01 a 07** deste roteiro. Não é preciso mostrar tela nem ler números pendentes. |
| **Captura real do terminal** | Projeto / Integração | **Após integração de `#1`, `#4` e `#8`** | Gravação de tela limpa rodando `python3 codigo_fonte.py` com menu, consulta de módulo, Dijkstra (`armazenamento` → `medico`) e cenário operacional. |
| **Mapa oficial e dados validados** | Projeto (`#2`, `#3`, `#5`, `#6`, `#7`) | **Após fechamento da versão de entrega** | `rede_colonia.pdf` e saídas reais da mesma versão do código para sincronizar rótulos e destaques no HyperFrames. |
| **Edição, motion e render final MP4** | Antigravity (`#11`) | **Follow-up após receber gravação + capturas** | Projeto HyperFrames em `video/`, verificação de áudio/quadros/duração e entrega do MP4 revisado para `#9`. |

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
- **Tempo:** `0:00–0:35` (**35 s**) · **Enquadramento:** Tela cheia com lower-third → transição para card dos 8 módulos (split 50/50 à direita).
- **Rota de movimento sustentado:** *Staged reveals* — cada módulo acende como nó no painel direito exatamente na palavra em que Guilherme o nomeia (nunca todos despejados juntos).
- **Áudio:** Voz principal limpa + cama musical sutil entrando no primeiro compasso forte (~0,14 sob a voz, se houver trilha aprovada) + *soft pop* discreto no surgimento dos módulos essenciais.

**Fala pronta (Guilherme):**
> "Olá! Somos o Grupo 34 e apresentamos o SIGIC — o Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia — desenvolvido para a Aurora Siger em Python padrão na Fase 4 da FIAP.
> A colônia opera sobre oito módulos fixos: habitação, controle, armazenamento de energia, agricultura, laboratório, comunicação, suporte médico e produção de oxigênio.
> Como uma smart grid, o SIGIC integra armazenamento, monitoramento, reconfiguração de rotas e prioridade de atendimento para manter a colônia viva mesmo sob falha ou escassez."

**Notas de tela (HyperFrames):**
- `0:00–0:04`: Título conciso sobre scrim escuro (`SIGIC · Aurora Siger`, subtítulo `FIAP PBL — Fase 4 · Grupo 34`), estático após aterrissagem.
- `0:11–0:24`: Surgimento escalonado dos 8 nós com seus IDs fixos (`habitat`, `controle`, `armazenamento`, `agricultura`, `laboratorio`, `comunicacao`, `medico`, `oxigenio`), destacando visualmente o nó `armazenamento` como fonte e sinalizando os essenciais (`habitat`, `medico`, `oxigenio`, e `controle` conforme os dados).
- `0:24–0:35`: Quatro indicadores curtos da smart grid (*Armazenamento*, *Monitoramento*, *Reconfiguração*, *Prioridades*) alinhados às palavras-âncora.

---

### Bloco 02 — Estruturas de Dados & Modelagem do Grafo
- **Tempo:** `0:35–1:15` (**40 s**) · **Enquadramento:** Split 50/50 (Guilherme à esquerda `960×1080`, diagrama evolutivo à direita `960×1080`).
- **Transição de entrada (`0:35`):** *Cut-the-curve* na direção dominante (**LEFT**), carregando os 8 nós já presentes no Bloco 01 para o palco do grafo.
- **Rota de movimento sustentado:** *One diagram that grows* — os 8 nós ganham arestas não dirigidas ponderadas em `km` e se conectam às representações em memória (`list`, `tuple`, `dict`, `construir_grafo` e matriz de adjacência).
- **Áudio:** Voz limpa + *soft key tick* na revelação do contrato `dict[str, dict[str, float]]`.

**Fala pronta (Guilherme):**
> "Para representar a colônia usando só a biblioteca padrão do Python, cada estrutura tem um papel claro: listas guardam coleções, tuplas registram dados fixos e dicionários permitem consulta direta pelo ID de cada módulo.
> A malha nominal é um grafo não dirigido com peso único, não negativo, igual à distância em quilômetros.
> Da mesma base de arestas derivamos a lista de adjacência — retornada por `construir_grafo` — e a matriz de adjacência.
> E todas as funções recebem essa rede sem modificar a entrada original, mantendo o sistema coerente com o mapa em PDF."

**Notas de tela (HyperFrames):**
- `0:35–0:49`: Mapeamento visual limpo sem lista de bullets: três rótulos diretos conectados ao grafo (`list` → coleções, `tuple` → registros fixos, `dict` → consulta por ID).
- `0:49–1:03`: As conexões da topologia oficial (extraídas do mesmo conjunto de dados de `#2` e `#6`) desenham-se entre os 8 nós com unidade explícita `km` (sem setas direcionais).
- `1:03–1:15`: Quadro de contrato técnico em destaque legível: `construir_grafo() -> dict[str, dict[str, float]]` + selo `Entrada imutável` + miniatura real conferida do `rede_colonia.pdf` (`#6`).

---

### Bloco 03 — Exploração e Roteamento: BFS, DFS e Dijkstra
- **Tempo:** `1:15–1:55` (**40 s**) · **Enquadramento:** Split 50/50 (ou full-canvas com PiP se a malha precisar de mais área para animar camadas e rotas com clareza).
- **Transição de entrada (`1:15`):** *Cut-the-curve* (**LEFT**), mantendo o mesmo grafo como elemento portador contínuo.
- **Rota de movimento sustentado:** *Animated sequences* — a mesma malha executa em sequência: (1) onda em camadas da BFS a partir de `armazenamento`, (2) trilha em profundidade da DFS, (3) corte simulado de uma aresta em cópia da rede para conexões críticas e (4) realce da rota mínima de Dijkstra de `armazenamento` até `medico`.
- **Áudio:** Voz limpa + marcação sonora sutil na detecção de ligação crítica e no fechamento da rota de Dijkstra (pico 1 quadro após a imagem).

**Fala pronta (Guilherme):**
> "Sobre essa malha, aplicamos três algoritmos fundamentais.
> A BFS explora a rede em camadas a partir do armazenamento, revelando o alcance por proximidade.
> A DFS avança em profundidade para inspecionar ramos e conectividade.
> Removendo uma conexão por vez em uma cópia da rede, identificamos ligações críticas: aquelas capazes de isolar módulos, destacando impacto nos essenciais.
> Já o algoritmo de Dijkstra calcula o caminho mínimo ponderado em quilômetros — como do armazenamento ao suporte médico — reconstrói a rota e, quando uma conexão falha, recalcula o desvio sempre que existir rota alternativa, mantendo a rede nominal intacta."

**Notas de tela (HyperFrames):**
- `1:15–1:25`: **BFS** — anéis de distância em saltos partindo de `armazenamento`.
- `1:25–1:32`: **DFS** — traçado contínuo por ramo com registro de visitados.
- `1:32–1:42`: **Conexões críticas** — a malha se duplica visualmente com selo `Cópia de cenário`; uma ligação é removida temporariamente sem alterar a rede nominal, destacando eventuais módulos isolados (gancho concreto a conferir na versão integrada de `#3`/`#2`: remoção de ligação crítica isolando módulo essencial de suporte à vida, como `oxigenio`).
- `1:42–1:55`: **Dijkstra** — rota luminosa ligando `armazenamento` → `medico` com soma de custo em `km` (valores preenchidos apenas a partir da versão integrada de `#4`/`#1`) e indicação de desvio sob falha quando houver rota alternativa (ou sinalização de destino inalcançável em caso de isolamento).

---

### Bloco 04 — Modelagem Matemática & Otimização de Perdas
- **Tempo:** `1:55–2:30` (**35 s**) · **Enquadramento:** Split 50/50 (Guilherme à esquerda + gráfico/modelo à direita).
- **Transição de entrada (`1:55`):** *Cut-the-curve* (**LEFT**), separando visualmente o rótulo `km (Dijkstra)` do novo eixo `kWh (Perdas)` para reforçar que são indicadores distintos.
- **Rota de movimento sustentado:** *Staged reveals* + curva de perda animada até o ponto crítico da derivada, seguida de pausa breve (*stillness before climax*, 0,4 s) antes de revelar a comparação *Referência vs. Otimizado*.
- **Áudio:** Voz limpa; som sutil de aterrissagem quando o ponto de mínimo trava na curva.

**Fala pronta (Guilherme):**
> "Um ponto essencial da nossa modelagem é separar dois indicadores: o menor caminho em quilômetros do Dijkstra e a minimização de perdas energéticas.
> No modelo energético, demanda, energia fornecida e perdas usam sempre quilowatt-hora por intervalo, sem misturar unidades.
> Com dados sintéticos didáticos e hipóteses explícitas, aplicamos cálculo diferencial: derivamos a função de perda e avaliamos candidatos internos e extremos do domínio físico.
> Assim, comparamos o cenário de referência com o otimizado e observamos, no modelo simulado, a redução de perdas na distribuição de energia."

**Notas de tela (HyperFrames):**
- `1:55–2:04`: Cartão comparativo direto em dois blocos: **Distância mínima (`km`) ≠ Menor perda energética (`kWh`)**.
- `2:04–2:13`: Faixa de consistência de unidades: `Demanda (kWh)` · `Fornecimento (kWh)` · `Perda (kWh)` + aviso discreto `Dados sintéticos didáticos`.
- `2:13–2:30`: Curva real da função de perda definida em `#5` (fórmula e valores preenchidos exatamente da versão integrada), marcando derivada zero (`dP/dx = 0`), checagem dos extremos do domínio e barra comparativa *Referência vs. Otimizado* com selo `Redução observada no modelo simulado`.

---

### Bloco 05 — Sustentabilidade (ESG), Prioridades & Governança
- **Tempo:** `2:30–3:05` (**35 s**) · **Enquadramento:** Tela cheia com cards flutuantes translúcidos escuros (ou split 50/50 com painel ESG à direita).
- **Transição de entrada (`2:30`):** *Cut-the-curve* (**LEFT**), levando o indicador de economia de perda diretamente para o pilar **E (Ambiental)**.
- **Rota de movimento sustentado:** *Staged reveals* — três faixas horizontais de leitura rápida que se revelam na cadência da fala (*Ambiental* → *Social / Prioridades* → *Governança*), sem blocos de texto corrido.
- **Áudio:** Voz limpa; cama musical mantém base estável preparando o mergulho para a demonstração ao vivo.

**Fala pronta (Guilherme):**
> "Toda essa engenharia se conecta diretamente à sustentabilidade e à governança da colônia.
> No aspecto ambiental, reduzir perdas, preservar o armazenamento e planejar redundância orientam o combate ao desperdício energético.
> No social, prioridade numérica menor é atendida primeiro: em escassez ou falha, o sistema prioriza os módulos essenciais — habitação, suporte médico, oxigênio e controle conforme os dados — e gera alerta quando faltar cobertura.
> Na governança, propomos procedimentos de revisão periódica de prioridades, registro dos motivos de decisão e gatilhos de intervenção humana, distinguindo com transparência o que o sistema simula do que são melhorias propostas."

**Notas de tela (HyperFrames):**
- `2:30–2:40`: **E — Ambiental:** `Redução de perdas (kWh)` · `Uso responsável do armazenamento` · `Redundância planejada`.
- `2:40–2:52`: **S — Social & Prioridades:** selo claro `Prioridade menor = atendida primeiro` · `Prioriza módulos essenciais` (`habitat`, `medico`, `oxigenio`, e `controle` conforme os dados de `#2`/`#7`) · `Alerta se faltar cobertura`.
- `2:52–3:05`: **G — Governança (procedimentos propostos):** quatro marcadores objetivos (`Revisão de prioridades`, `Registro de decisão`, `Intervenção do operador`, `Simulado ≠ Proposta`), alinhados ao texto final de `#7`.

---

### Bloco 06 — Demonstração Real no Terminal (`python3 codigo_fonte.py`)
- **Tempo:** `3:05–4:05` (**60 s**) · **Enquadramento:** **Terminal real em foco principal (~88–92% da tela, 100% legível)** + Guilherme em **PiP compacto** no canto superior direito (`1432, 28, 460×258`) que recolhe suavemente se alguma linha longa do terminal precisar da largura total.
- **Transição de entrada (`3:05`) — Decisão de Direção Principal (Carrier / Elo Grafo → Terminal):**
  - **Vetor reservado `Z-forward` (zoom-through):** no final do Bloco 05, a linha luminosa da rota `armazenamento` → `medico` do grafo atravessa o corte em Z-push e **se acopla à barra de cabeçalho do terminal real** (mini-mapa/breadcrumb de rota sempre discreto no topo), enquanto o quadro de Guilherme reduz em movimento contínuo para o PiP.
  - **Legibilidade acima de tudo:** a janela do terminal permanece estável em foco (sem rotação 3D exagerada, sem desfoque sobre o texto e sem cortes abruptos antes de o espectador conseguir ler cada saída). Cada resultado importante ganha **0,4–0,75 s de pausa limpa** (*stillness before climax*) e um destaque sutil de moldura/sublinhado apenas na linha relevante.
- **Rota de movimento sustentado:** *Sequenced UI life* + *Camera with intent* (zoom suave 1,0× → 1,15× sobre a área de saída apenas quando necessário para leitura em 1080p, retornando ao plano aberto antes da próxima ação).
- **Áudio:** Voz limpa; som discreto de *key tick* / *enter* somente na execução do comando real (ou sem efeitos extras se o áudio da voz já preencher bem).

**Falas prontas (Guilherme) — gravar com ~1,5 s de pausa entre 6A, 6B, 6C e 6D:**

- **6A — Execução e Menu (`3:05–3:17` · 12 s):**
  > "Agora vamos ver o SIGIC rodando de verdade no terminal, com `python3 codigo_fonte.py`. O menu carrega a malha nominal dos oito módulos em Python puro."
  *(Pausa de 1,5 s — tela mostra o comando real, o menu do SIGIC e a visualização da rede nominal)*

- **6B — Consulta de Módulo (`3:17–3:29` · 12 s):**
  > "Primeiro, consultamos um módulo pelo identificador fixo. Na tela aparecem consumo, prioridade, status e todas as conexões diretas daquele ponto."
  *(Pausa de 1,5 s — tela mostra a consulta real de um módulo, ex.: `medico` ou `armazenamento`, com destaque nos campos reais)*

- **6C — Dijkstra: `armazenamento` → `medico` (`3:29–3:46` · 17 s):**
  > "Em seguida, rodamos Dijkstra do armazenamento até o suporte médico. O terminal exibe a rota reconstruída e a distância total em quilômetros; ao lado, no gráfico, comparamos esse custo frente a outra rota válida da mesma malha."
  *(Pausa de 2 s — terminal exibe a saída real da opção 4: apenas a rota reconstruída e a distância total em `km`; em painel/gráfico separado no HyperFrames, fora do texto do terminal, mostramos a comparação de custo frente a outra rota válida da mesma versão integrada da malha, enquanto a barra-elo do grafo no topo acende os nós retornados pelo código)*

- **6D — Cenário Operacional (`3:46–4:05` · 19 s):**
  > "Por fim, executamos um cenário operacional em cópia da rede: o sistema recalcula desvios quando há rota alternativa ou aplica prioridades sob escassez — exibindo demanda, perdas em quilowatt-hora e alertas quando faltar cobertura essencial — preservando intacta a topologia nominal."
  *(Pausa de 2 s — tela mostra a execução real de `#8`, com destaque na nova rota/prioridades/alerta e confirmação de que a rede nominal segue inalterada)*

> **Opcional (não obrigatório):** se, após o fechamento de `#1`, `#4` e `#8`, Guilherme quiser gravar 1 frase curta em off (8–10 s) citando o valor exato de km ou kWh que apareceu na tela, podemos encaixar no Bloco 06C/6D. **Porém o roteiro acima já funciona completo de ponta a ponta sem nenhum retake**, porque o próprio terminal real + os callouts sincronizados exibem os números exatos da entrega.

---

### Bloco 07 — Fechamento & Consistência da Entrega
- **Tempo:** `4:05–4:20` (**15 s**) · **Enquadramento:** Retorno suave de Guilherme para tela cheia (ou split final com o selo do SIGIC) → cartão final limpo com hold estático de **2 s**.
- **Transição de entrada (`4:05`):** **Vetor reservado `Upward` (elevação)** — o resultado validado do terminal sobe e se consolida na síntese final do sistema.
- **Rota de movimento sustentado:** *Staged reveals* curto → aterrissagem limpa + *hold* final imóvel de 2,0 s (sem animação ociosa).
- **Áudio:** Voz limpa + resolução da cama musical em tempo forte com *fade-out* limpo até `4:20`.

**Fala pronta (Guilherme):**
> "Assim, o SIGIC une grafo, algoritmos, otimização energética e governança sobre uma única base verificável — integrando código, mapa e simulações.
> Muito obrigado por assistir à apresentação do Grupo 34!"

**Notas de tela (HyperFrames):**
- `4:05–4:14`: Retorno ao apresentador + faixa limpa com os 4 pilares integrados (`Código Python` · `Mapa PDF` · `Simulações` · `ESG & Governança`).
- `4:14–4:20`: Cartão final enxuto (`SIGIC · Aurora Siger`, `FIAP PBL — Fase 4 · Grupo 34`), estático nos últimos 2 segundos.

---

## 4. Direção em HyperFrames & Motion Doctrine (Plano Técnico para `video/`)

Esta seção registra as decisões técnicas que guiarão a montagem em `video/` assim que as mídias reais chegarem (baseadas nas skills `hyperframes` e `motion-doctrine` e na referência `motion-design-hyperframes.md`):

### 4.1 Contrato de Render e Arquitetura do Projeto

- **Resolução e taxa:** `1920×1080`, `30 fps`, duração cravada em `data-duration` igual ao corte real da voz (alvo `~260 s`, teto absoluto `300 s`).
- **Estrutura de arquivos prevista no follow-up:**
  - `video/index.html` — composição raiz (somente hosts de cena, vídeos/capturas e faixas `<audio>` com `id` explícito; variáveis de marca e textos em `data-var-text` / CSS vars).
  - `video/compositions/scene-01-abertura.html` ... `video/compositions/scene-07-fechamento.html` — uma sub-composição por bloco (evitando aviso `timeline_track_too_dense` e mantendo edição modular).
  - `video/ledger.json` — *Vector Ledger* formal validado por `seam-gate.mjs` antes do render final.
  - `video/assets/` — mídia local de trabalho (com mídias brutas/grandes fora do Git público).
- **Zonas seguras:** todo elemento gráfico dentro dos **90% action-safe**; títulos, legendas e linhas críticas do terminal dentro dos **80% title-safe**.
- **Regras de contrato HyperFrames:**
  - Nenhuma mutação de `display`/`visibility`/`autoAlpha` diretamente em `.clip` (sempre animar elemento filho).
  - Nenhuma animação via `left`/`top`/`width`/`height` (somente transforms GPU via GSAP com timelines pausadas em `window.__timelines`).
  - Mídias `<video>` re-encodadas com `-g 30` (keyframe a cada 1 s) para seek preciso frame a frame; faixas de áudio separadas com `<audio id="...">` normalizadas para **-16 a -14 LUFS** e **≤ -1 dBTP**.

### 4.2 Vector Ledger Planejado (Continuidade entre Cortes)

| Corte | Tempo est. | Saída → Entrada | Vetor | Técnica | Elemento Portador (*Carrier*) |
| --- | --- | --- | --- | --- | --- |
| S1→S2 | `0:35` | Bloco 01 → Bloco 02 | **LEFT** (corrente) | `cut-the-curve` | Os 8 nós da colônia deslizando para o palco do grafo |
| S2→S3 | `1:15` | Bloco 02 → Bloco 03 | **LEFT** (corrente) | `cut-the-curve` | O grafo ponderado em `km` permanece no quadro e inicia BFS |
| S3→S4 | `1:55` | Bloco 03 → Bloco 04 | **LEFT** (corrente) | `cut-the-curve` | Rótulo de custo se desdobra em `km` vs. eixo `kWh` |
| S4→S5 | `2:30` | Bloco 04 → Bloco 05 | **LEFT** (corrente) | `cut-the-curve` | Indicador de perda otimizada alimenta o pilar Ambiental (E) |
| S5→S6 | `3:05` | Bloco 05 → Bloco 06 | **Z-forward** (reservado) | `zoom-through` / morph | **Rota `armazenamento` → `medico` atravessa o corte e vira barra-elo no topo do terminal real** |
| S6→S7 | `4:05` | Bloco 06 → Bloco 07 | **Upward** (reservado) | `cut-the-curve` (Y+) | Saída validada do terminal eleva-se para o fechamento integrado |

- **Anti-padrões banidos:** zero crossfades entre cenas, zero *idle wobble* (`float`/`breathe`/`pulse`), zero `bounce.out`/`elastic.out`, zero troca de direção sem causa visível e zero títulos se mexendo após aterrissar.
- **Referências aplicadas:**
  - *Tendril · Microsoft Hybrid Work*: o grafo/rota atravessa o corte conceitual e ganha função operacional no cabeçalho da demonstração.
  - *Ordinary Folk · Webflow Ecommerce*: no momento em que o terminal assume o foco, a interface conduz o olhar e reserva pausa real para leitura do resultado antes do próximo corte.
  - *DIA · Verizon 5G Launch*: palavras-âncora da fala (`km`, `kWh`, `prioridade menor`, `cópia de cenário`) recebem contraste tipográfico pontual sem virar slide de bullets.

---

## 5. Guia de Captura do Terminal Real (Após `#1`, `#4` e `#8`)

Para que o Bloco 06 fique cristalino em 1080p mesmo em telas menores:

1. **Ambiente limpo:** abrir um terminal em **1920×1080** (ou janela 16:9 sem barras distrativas), tema escuro de alto contraste (fundo `#0B101B` ou similar, texto branco/cinza claro), **fonte monospace 18–22 pt** (ex.: JetBrains Mono, Cascadia Mono ou DejaVu Sans Mono).
2. **Privacidade no prompt:** configurar `export PS1='$ '` e executar a partir da pasta do pacote (`python3 codigo_fonte.py`) para **não** exibir usuário do sistema, caminhos privados ou variáveis sensíveis.
3. **Sequência exata de gravação (30 fps, sem cortes bruscos, esperando 2 s após cada saída):**
   - **Tomada T1 — Menu e visualização da rede:** executar `python3 codigo_fonte.py`, aguardar o menu aparecer, abrir a visualização da rede nominal e aguardar 2 s.
   - **Tomada T2 — Consulta de módulo:** consultar um módulo por ID (preferencialmente `medico` ou `armazenamento`) e aguardar 2 s para leitura dos atributos e vizinhos.
   - **Tomada T3 — Caminho mínimo (Dijkstra):** acionar a opção 4 do menu para calcular `armazenamento` → `medico`, registrando a saída real do terminal (rota reconstruída e distância total em `km`) e aguardando 2,5 s. A comparação com outra rota válida da mesma malha entra em gráfico separado no HyperFrames (não no texto do terminal, pois a opção 4 imprime apenas uma rota).
   - **Tomada T4 — Cenário operacional:** executar o cenário de falha/manutenção ou escassez de energia (`#8`), mostrando nova rota ou atendimento por prioridade, demanda/energia/perdas em `kWh`, alerta de carga essencial e confirmação de que a topologia nominal não foi alterada, aguardando 2,5 s.
4. **Conferência obrigatória:** registrar o **hash de commit** da versão do código usada na captura para garantir que `codigo_fonte.py`, `rede_colonia.pdf` e o vídeo pertençam exatamente à mesma versão entregue em `#10`.

---

## 6. Mídias e Insumos Necessários para a Etapa de Edição (Follow-up `#11`)

> **Atenção:** a edição final em HyperFrames **não** usará mídia simulada nem números inventados. Os arquivos abaixo serão usados localmente em `video/assets/` (fora do Git público quando forem brutos de câmera ou arquivos pesados):

| # | Arquivo / Insumo esperado | Origem | Obrigatório? | Observações |
| --- | --- | --- | --- | --- |
| 1 | Gravação do apresentador (`guilherme_apresentacao.mp4` ou `bloco01.mp4`…`bloco07.mp4`) | Guilherme (a partir deste roteiro) | **Sim** | 16:9, 1080p, 30 fps, áudio limpo, 2 s de silêncio nas pontas. Enviar fora do repo público. |
| 2 | Captura real do terminal (`terminal_sigic_demo.mp4` ou `T1`…`T4`) | Pós-integração `#1`, `#4`, `#8` | **Sim** | 16:9, 1080p, 30 fps, `python3 codigo_fonte.py`, `PS1='$ '`, fonte 18–22 pt. |
| 3 | Saídas reais de texto / log da mesma execução (`saidas_referencia.txt` ou commit integrado) | `#1`, `#3`, `#4`, `#5`, `#8` | **Sim** | Garante que cada rótulo, distância em `km`, perda em `kWh` e módulo crítico nos gráficos do vídeo bata 100% com o terminal. |
| 4 | Mapa ponderado final (`rede_colonia.pdf`) | `#6` (Davi) | **Sim** | Referência visual oficial dos 8 módulos, conexões e pesos em `km`. |
| 5 | Resumo ESG / Governança fechado | `#7` (Lorenzo) | **Sim** | Alinhamento final dos rótulos do Bloco 05. |
| 6 | Trilha sonora instrumental neutra (livre de direitos) | Opcional / local | **Opcional** | Volume ~0,14 sob a voz; se não houver trilha aprovada, entregar com voz limpa e efeitos pontuais sem música forçada. |

---

## 7. Checklist de Validação Antes da Entrega para `#9` (Etapa Seguinte)

- [ ] **Coerência de versão:** vídeo gravado/capturado com a mesma versão de `codigo_fonte.py`, `rede_colonia.pdf` e dados de `#1`–`#8`.
- [ ] **Cobertura completa:** infraestrutura (8 módulos), estruturas e grafo, BFS/DFS/conexões críticas/Dijkstra, modelagem matemática (`km` ≠ `kWh`), ESG/prioridades/governança e demonstração real no terminal.
- [ ] **HyperFrames e Motion Doctrine:** `seam-gate.mjs` passa sem erros, `npx hyperframes check --json` sem erros, `npx hyperframes snapshot --review` inspecionado (legibilidade do terminal, ausência de sobreposição e zonas seguras).
- [ ] **Áudio e duração:** verificado via `npx hyperframes audio <video.mp4> --json` (loudness `-16` a `-14 LUFS`, pico `≤ -1 dBTP`, sem clipping) e duração final **≤ 5:00** (alvo `~4:20`).
- [ ] **Privacidade:** nenhum dado pessoal, bruto de câmera, chave ou link não listado exposto no repositório público.
- [ ] **Handover para `#9`:** MP4 final + notas de conferência entregues para publicação como **Não listado** no YouTube e geração de `link_video.txt` para `#10`.
