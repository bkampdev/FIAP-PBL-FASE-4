# Roteiro e Plano de Direção — Vídeo SIGIC (Aurora Siger)

- **Sistema:** Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia (**SIGIC**)
- **Projeto:** FIAP PBL — Fase 4 — Grupo 34 (*Capítulo 1: A Aurora Sustenta a Energia que Mantém a Colônia Viva*)
- **Issue de produção:** `#11` (edição em HyperFrames) · **Publicação:** `#9` (YouTube **Não listado** e `link_video.txt` para `#10`)
- **Apresentação (gravação):** Guilherme (`bkampdev`)
- **Coordenação e revisão do vídeo:** Gabriel (`ItsTheContext`)
- **Versão técnica validada (`main`):** `df353507f1d80d2f6e574f73f5fda78a814f883b` *(46 testes aprovados em Python 3.11 stdlib; capturas reais e saídas do terminal conferidas byte a byte)*
- **Falas finais entregues para gravação (sincronizadas linha a linha):** [`docs/video/falas_gravacao.md`](falas_gravacao.md)
- **Formato alvo:** 16:9 · **1920×1080 (1080p)** · **30 fps** · MP4 (H.264 / AAC)
- **Duração alvo:** **4m15s (255 s)** · **Limite obrigatório:** **5m00s (300 s)** *(margem de segurança de 45 s)*

> **Regra de integridade deste roteiro:** todas as falas abaixo são idênticas às entregues ao apresentador em [`docs/video/falas_gravacao.md`](falas_gravacao.md), com números, rotas, perdas estimadas e alertas validados diretamente no commit `df353507f1d80d2f6e574f73f5fda78a814f883b` da `main` (46 testes aprovados) e nos 6 clipes reais de terminal já capturados. A montagem em HyperFrames (`video/`) aguarda apenas o vídeo bruto da apresentação do Guilherme.

---

## 1. Mapa de Duração e Cobertura da Rubrica

| Bloco | Tema | Tempo | Duração | Palavras | O que cobre (Critérios `#9` e `#11`) |
| --- | --- | --- | --- | --- | --- |
| **01** | A Aurora Siger | 0:00–0:30 | 30 s | 71 | Contexto da colônia, papel do SIGIC, os 8 módulos fixos e efeito de falha/escassez |
| **02** | Grafo e estruturas de dados | 0:30–1:08 | 38 s | 88 | Vértices, 8 ligações bidirecionais em `km` (14 km), anel redundante, lista de tuplas, dicionários (`MODULOS`/adjacências) e matriz de adjacência |
| **03** | Buscas e caminhos mínimos | 1:08–1:46 | 38 s | 88 | BFS por camadas, DFS em profundidade, 4 conexões críticas em cópia da rede (`controle–oxigenio` isola `oxigenio`), Dijkstra ponderado em `km` |
| **04** | Perdas de energia | 1:46–2:22 | 36 s | 85 | `L(x) = a·x² + b·(D − x)²` com derivada e limites de capacidade; cenário nominal `D = 80 kWh` (`40/40` → `8,00 kWh` vs. `48/32` → `7,68 kWh`, coeficientes hipotéticos) |
| **05** | Sustentabilidade e governança | 2:22–2:55 | 33 s | 75 | Redução de perdas, reserva armazenada, critério N-1 para `oxigenio`, prioridade a essenciais com alerta de cobertura e governança humana (`docs/esg.md`, SHA `6748eeb`) |
| **06** | Demonstração no terminal (`python3 codigo_fonte.py`) | 2:55–4:00 | 65 s | 129 | Execução real em `df353507` (6A–6E): opção `1` (rede e matriz), opção `2` (`medico`: atributos), opção `3` (BFS, DFS e 4 conexões críticas com `controle–oxigenio`), opção `4` (`3 km`) + opção `5` `falha` (`5 km`), opção `5` `escassez` (`40/80 kWh`, `oxigenio` conectado com alerta crítico energético) |
| **07** | Fechamento | 4:00–4:15 | 15 s | 32 | Síntese de redundância, pontos de isolamento e intervenção humana + encerramento do Grupo 34 |
| **Total** | | **0:00–4:15** | **255 s (4m15)** | **568** | **Ritmo médio ~145 palavras/min (~3m55s falados) + ~20 s de pausas de leitura do terminal e hold final** |

---

## 2. Guia Prático de Gravação e Status das Frentes

### 2.1 Estado consolidado das mídias e dependências

| Frente | Responsável | Status | Artefato / SHA |
| --- | --- | --- | --- |
| **Apresentação em vídeo (fala + câmera)** | Guilherme (`bkampdev`) | **Liberado — aguardando bruto** | Falas sincronizadas em [`docs/video/falas_gravacao.md`](falas_gravacao.md) (568 palavras, Blocos 01–07 e 06A–06E). |
| **Captura real do terminal (`df353507`)** | Gabriel — Captura | **Concluída e verificada** | `terminal-sigic.mp4` (`e23053e1...`) + 6 clipes reais (`01-rede.mp4`, `02-consulta.mp4`, `03-conectividade.mp4` `84ff5ef4...`, `03-rota-3-km.mp4`, `04-falha-5-km.mp4`, `05-escassez.mp4`), 1920×1080, 30 fps, H.264 sem áudio. |
| **Código e testes integrados** | `main` | **Validado** | `df353507f1d80d2f6e574f73f5fda78a814f883b` (46 testes aprovados, Python 3.11 stdlib). |
| **ESG e Governança (`docs/esg.md`)** | Lorenzo (`Rocha0306`, PR #26) | **Sincronizado** | `6748eebd310ba9a092c1bb90da7d2f55052ff153` (nome oficial SIGIC e números 100% alinhados). |
| **Mapa oficial (`rede_colonia.pdf`)** | Davi (`#6`) | **Aguardando confirmação visual final** | Conferir página 1 sem sobreposição de IDs antes de exibir miniatura no Bloco 02 (ou usar vetor derivado de `dados.py` / página 2). |
| **Montagem e render final MP4** | Gabriel — HyperFrames (`#11`) | **Aguardando bruto do apresentador** | Projeto modular em `video/`, verificação via CLI HyperFrames e entrega do MP4 revisado para `#9`. |

### 2.2 Especificações técnicas de câmera, enquadramento e áudio

- **Orientação e resolução:** horizontal **16:9**, **1920×1080 (1080p)**, **30 fps** (se disponível, combinando com o render HyperFrames para seek sem engasgos).
- **Enquadramento:** plano médio-curto (cabeça e ombros, câmera na altura dos olhos).
  - **Posição recomendada no quadro:** corpo centralizado ou levemente deslocado para a **esquerda do quadro**, deixando respiro acima da cabeça (~10–15% do topo) para suportar tela cheia com lower-third, split 50/50 (`960×1080`) e PiP compacto (`460×258` px) durante o terminal.
- **Iluminação e fundo:** luz frontal suave, ambiente organizado e sem informações pessoais visíveis.
- **Áudio:**
  - Microfone próximo (20–30 cm), ambiente silencioso.
  - **Regra dos 2 segundos:** manter **2 segundos de silêncio** antes de começar e **2 segundos de silêncio** após encerrar cada bloco.
  - **Pausas no Bloco 06:** fazer uma pausa calma (~1,5–2 s) entre as falas **A, B, C, D e E** para encaixar cada clipe real do terminal.
  - **Dicção dos termos técnicos:** *SI-GIC*, *Au-ro-ra Si-ger*, *B-F-S*, *D-F-S*, *Dáikstra* (Dijkstra), *quilowatts-hora* (`kWh`), *Python*.

> **Privacidade e repositório público:** **não** faça commit dos arquivos brutos de câmera nem dos MP4s no repositório público.

---

## 3. Roteiro Completo — Falas, Tempos, Enquadramento e Direção Visual

### Bloco 01 — A Aurora Siger
- **Tempo:** `0:00–0:30` (**30 s**) · **Enquadramento:** Tela cheia com lower-third → split 50/50 com surgimento escalonado dos 8 módulos à direita.
- **Movimento sustentado:** *Staged reveals* — cada módulo acende como nó no painel direito na palavra em que Guilherme o nomeia.
- **Áudio:** Voz principal limpa + cama musical sutil opcional (~0,14 sob a voz) + *soft pop* discreto no destaque dos módulos essenciais.

**Fala pronta (Guilherme):**
> Olá! Somos o Grupo 34. Nosso projeto é o SIGIC, Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia, desenvolvido em Python para a Fase 4 da FIAP.
>
> A Aurora Siger tem oito módulos: habitação, centro de controle, armazenamento de energia, agricultura, laboratório, comunicação, suporte médico e produção de oxigênio. Simulamos como esses módulos se conectam e como a distribuição de energia muda quando uma ligação falha ou a energia fica escassa.

**Notas de tela (HyperFrames):**
- `0:00–0:04`: Título conciso sobre scrim escuro (`SIGIC · Aurora Siger`, subtítulo `FIAP PBL — Fase 4 · Grupo 34`), estático após aterrissagem.
- `0:10–0:22`: Surgimento escalonado dos 8 nós com IDs fixos (`habitat`, `controle`, `armazenamento`, `agricultura`, `laboratorio`, `comunicacao`, `medico`, `oxigenio`), marcando `armazenamento` (`150 kWh`) como reserva central e os 4 essenciais P1 (`habitat`, `controle`, `medico`, `oxigenio`).
- `0:22–0:30`: Indicação visual curta dos dois modos de contingência (*Falha de ligação* · *Escassez de energia*).

---

### Bloco 02 — Grafo e estruturas de dados
- **Tempo:** `0:30–1:08` (**38 s**) · **Enquadramento:** Split 50/50 (Guilherme à esquerda `960×1080`, diagrama evolutivo à direita `960×1080`).
- **Transição de entrada (`0:30`):** *Cut-the-curve* na direção dominante (**LEFT**), trazendo os 8 nós do Bloco 01 para o palco do grafo.
- **Movimento sustentado:** *One diagram that grows* — os 8 nós ganham as 8 arestas não dirigidas em `km` (soma `14 km`), destacam o anel central (`armazenamento–controle–medico–habitat`) e se conectam às estruturas Python (`list[tuple]`, `dict`, `matriz_adjacencia`).
- **Áudio:** Voz limpa + *soft key tick* na revelação de `construir_grafo` e da matriz `8×8`.

**Fala pronta (Guilherme):**
> Cada módulo é um vértice do grafo. As oito ligações são bidirecionais, e o peso de cada uma é sua distância em quilômetros. Os quatro módulos do núcleo formam um anel, que oferece dois caminhos entre o armazenamento e o suporte médico.
>
> Em Python, guardamos as conexões em uma lista de tuplas. Cada tupla reúne dois módulos e a distância entre eles. Os dicionários organizam os atributos e as adjacências por identificador. Da mesma base, geramos a matriz de adjacência para consultar as ligações entre pares de módulos.

**Notas de tela (HyperFrames):**
- `0:30–0:47`: Desenho das 8 conexões oficiais de `arquivos_auxiliares/dados.py` sem setas direcionais (soma `14 km`), destacando o anel redundante `armazenamento – controle – medico – habitat` (`3 km` via `controle` e `5 km` via `habitat`).
- `0:47–1:08`: Mapeamento visual limpo das estruturas Python: `ARESTAS: list[tuple[str, str, float]]`, `MODULOS` e `construir_grafo() -> dict[str, dict[str, float]]`, `matriz_adjacencia()` (`8×8`, `0` na diagonal, `—` para `None`) + miniatura conferida de `rede_colonia.pdf` *(página 1 após revisão de etiquetas ou inventário da página 2)*.

---

### Bloco 03 — Buscas e caminhos mínimos
- **Tempo:** `1:08–1:46` (**38 s**) · **Enquadramento:** Split 50/50 (ou full-canvas com PiP para leitura confortável das camadas e pontes).
- **Transição de entrada (`1:08`):** *Cut-the-curve* (**LEFT**), mantendo o mesmo grafo como elemento portador contínuo.
- **Movimento sustentado:** *Animated sequences* — (1) onda em camadas da BFS a partir de `armazenamento`, (2) trilha em profundidade da DFS respeitando backtracking, (3) corte em cópia da rede destacando as 4 pontes e `controle–oxigenio`, e (4) realce da rota mínima de Dijkstra em `km`.
- **Áudio:** Voz limpa + marcação sonora sutil na ruptura da ponte `controle–oxigenio` e no travamento da rota de Dijkstra.

**Fala pronta (Guilherme):**
> A busca em largura, ou BFS, visita os módulos por camadas. A busca em profundidade, ou DFS, percorre um ramo antes de voltar e explorar outro.
>
> Para achar conexões críticas, retiramos uma ligação por vez em uma cópia da rede e verificamos quais módulos deixam de ser alcançáveis. Encontramos quatro conexões críticas. Se a ligação do centro de controle com a produção de oxigênio cair, o oxigênio fica isolado do armazenamento.
>
> Já o algoritmo de Dijkstra usa os pesos das ligações para encontrar a rota de menor distância.

**Notas de tela (HyperFrames):**
- `1:08–1:18`: **BFS** (`armazenamento → controle → habitat → comunicacao → medico → oxigenio → agricultura → laboratorio`) seguida de **DFS** (`armazenamento → controle → comunicacao → medico → habitat → agricultura → laboratorio → oxigenio`). *(Nota técnica: na animação da DFS, representar o retorno pelo ramo visitado nas passagens `comunicacao → medico` e `laboratorio → oxigenio`, nunca desenhar aresta inexistente.)*
- `1:18–1:38`: **Conexões críticas** — cópia do grafo (`Cópia de cenário · rede nominal intacta`) destacando as 4 pontes (`agricultura–habitat`, `agricultura–laboratorio`, `comunicacao–controle`, `controle–oxigenio`) e o isolamento exclusivo do essencial `oxigenio` quando `controle–oxigenio` é removida.
- `1:38–1:46`: **Dijkstra** — destaque nos pesos em `km` preparando o gancho para o modelo energético e a demonstração ao vivo.

---

### Bloco 04 — Perdas de energia
- **Tempo:** `1:46–2:22` (**36 s**) · **Enquadramento:** Split 50/50 (Guilherme à esquerda + fórmula, curva convexa e comparativo à direita).
- **Transição de entrada (`1:46`):** *Cut-the-curve* (**LEFT**), separando visualmente `km (Dijkstra)` do eixo `kWh (Perdas sobre energia alocada)`.
- **Movimento sustentado:** *Staged reveals* + curva quadrática convexa de `L(x)` animada até o ponto crítico `x* = bD/(a + b)`, seguida de pausa breve (0,4 s) antes da barra `8,00 → 7,68 kWh`.
- **Áudio:** Voz limpa; som sutil de aterrissagem quando o mínimo trava em `x = 48 kWh`.

**Fala pronta (Guilherme):**
> No modelo energético, dividimos uma quantidade de energia entre duas rotas disponíveis. A perda total é a soma das perdas quadráticas nas duas rotas. Aplicamos a derivada e comparamos o ponto de mínimo com os limites de capacidade.
>
> No cenário nominal, a distribuição de oitenta quilowatts-hora em partes iguais teria uma perda estimada de oito. Ao dividir em quarenta e oito e trinta e dois, a estimativa cai para sete vírgula sessenta e oito quilowatts-hora. Essa redução é um resultado da simulação, com coeficientes hipotéticos.

**Notas de tela (HyperFrames):**
- **Exibição obrigatória em tela (conforme indicação do roteiro final):**
  - `L(x) = a·x² + b·(D − x)²`
  - `D = 80 kWh`, `a = 0,002/kWh`, `b = 0,003/kWh`
  - `8,00 kWh (40/40) → 7,68 kWh (48/32)` · economia ilustrativa `-0,32 kWh` (`4,0%` da perda de referência, válida quando as duas rotas estão ativas e a divisão 60/40 é viável) · eficiência ilustrativa `90,0% → 90,4%`.
- **Nota de rigor metodológico:** indicar discretamente `Modelo sintético didático · perdas estimadas sobre a energia alocada (km ≠ kWh)` e não misturar no gráfico com o exemplo didático avulso `D = 100 kWh` (`12,5 → 12,0 kWh`) de `docs/energia.md`.

---

### Bloco 05 — Sustentabilidade e governança
- **Tempo:** `2:22–2:55` (**33 s**) · **Enquadramento:** Tela cheia com cards flutuantes translúcidos escuros (ou split 50/50 com painel ESG à direita).
- **Transição de entrada (`2:22`):** *Cut-the-curve* (**LEFT**), levando o ganho de eficiência do Bloco 04 para o pilar Ambiental (E).
- **Movimento sustentado:** *Staged reveals* — três faixas horizontais de leitura rápida (*Ambiental & Redundância* → *Social & Prioridades* → *Governança Humana*).
- **Áudio:** Voz limpa; cama musical mantém base estável preparando o corte para o terminal.

**Fala pronta (Guilherme):**
> Reduzir perdas ajuda a aproveitar a energia armazenada. A análise de conexões críticas também orienta a expansão. Uma segunda ligação para a produção de oxigênio reduziria sua dependência do centro de controle.
>
> Em escassez, o sistema prioriza os módulos essenciais e sinaliza quando a energia não cobre uma dessas cargas. Propomos que o operador revise os alertas, registre o motivo das decisões e acione o plano de contingência quando houver risco ao suporte à vida.

**Notas de tela (HyperFrames):**
- `2:22–2:36`: **E — Ambiental & Redundância:** `Perdas reduzidas (kWh)` · `Armazenamento central (150 kWh + 22 kWh locais)` · `Proposta N-1: 2ª ligação para oxigenio`.
- `2:36–2:45`: **S — Social & Prioridades:** `Prioridade menor = atendida primeiro` · `4 essenciais P1 = 50/80 kWh (habitat, oxigenio, medico, controle)` · `Alerta crítico se faltar cobertura`.
- `2:45–2:55`: **G — Governança (propostas em `docs/esg.md`, SHA `6748eeb`):** `Revisão de alertas pelo operador` · `Registro auditável de decisão` · `Plano de contingência` · selo `Simulado ≠ Proposta`.

---

### Bloco 06 — Demonstração no terminal (`python3 codigo_fonte.py`)
- **Tempo:** `2:55–4:00` (**65 s**) · **Enquadramento:** **Terminal real em foco principal (~90–94% da tela, 100% legível)** + Guilherme em **PiP compacto** (`460×258` px no canto inferior direito ou superior direito conforme a área livre de cada clipe, recolhendo quando o bloco de texto longo exigir largura total).
- **Transição de entrada (`2:55`) — Elo Visual Grafo → Terminal:**
  - **Vetor reservado `Z-forward` (zoom-through):** a rota `armazenamento → controle → medico (3 km)` atravessa o corte e se acopla à barra discreta no topo do terminal real, enquanto Guilherme reduz suavemente para o PiP.
  - **Legibilidade acima de tudo:** terminal plano, nítido, sem rotação 3D nem desfoque sobre texto; cada saída real recebe pausa limpa e destaque sutil apenas nas linhas-chave citadas na voz.

**Falas prontas (Guilherme) e mapeamento exato dos 6 clipes reais (`df353507`):**

- **6A — Menu, Rede e Matriz (`2:55–3:05` · 10 s):**
  > **A.** Aqui está o SIGIC rodando em Python. No menu, podemos visualizar a rede e a matriz de adjacência.
  - **Clipe real:** `clipes/01-rede.mp4` — mostra `$ python3 codigo_fonte.py`, menu, opção `1`, lista de adjacência (`8 módulos e 8 conexões (km)`, vizinhos diretos de cada módulo, ex.: `medico: controle: 2 km, habitat: 3 km`) e `Matriz de adjacência: 8 x 8`.

- **6B — Consulta do Suporte Médico (`3:05–3:15` · 10 s):**
  > **B.** Ao consultar o suporte médico, vemos que ele consome nove quilowatts-hora por intervalo e tem prioridade um.
  - **Clipe real:** `clipes/02-consulta.mp4` — mostra opção `2` → `medico` com os 7 atributos reais (`nome: Suporte médico`, `consumo_kwh: 9.0`, `prioridade: 1`, `capacidade_kwh: 4.0`, `comunicacao: True`, `status: ativo`, `essencial: True`). Destacar sutilmente `consumo_kwh: 9.0` e `prioridade: 1`. *(Os vizinhos diretos aparecem na opção `1` / clipe `01-rede.mp4`.)*

- **6C — Conectividade: BFS, DFS e Conexões Críticas (`3:15–3:28` · 13 s):**
  > **C.** Na opção de conectividade, aparecem a BFS, a DFS e as quatro conexões críticas. Essa ligação aqui, entre controle e oxigênio, isola um módulo essencial se for interrompida.
  - **Clipe real:** `clipes/03-conectividade.mp4` *(SHA-256 `84ff5ef4...`, 7,43 s, 3 s de hold após saída)* — mostra opção `3` → `armazenamento`, com BFS, DFS e as 4 conexões críticas; aplicar destaque luminoso exato na linha **`controle — oxigenio: oxigenio (essencial)`** quando Guilherme diz *"Essa ligação aqui, entre controle e oxigênio"*. *(PiP no canto inferior direito para manter a largura superior livre para as linhas BFS/DFS.)*

- **6D — Dijkstra (`3 km`) e Falha (`5 km`) (`3:28–3:45` · 17 s):**
  > **D.** Do armazenamento até o suporte médico, Dijkstra encontra três quilômetros via centro de controle. Na simulação de falha dessa ligação com o suporte médico, a rota alternativa passa pela habitação e mede cinco quilômetros.
  - **Clipes reais:** `clipes/03-rota-3-km.mp4` (opção `4`: `Rota: armazenamento -> controle -> medico | distância: 3 km`) seguido de `clipes/04-falha-5-km.mp4` (opção `5` → `falha`: `rota_medico: (['armazenamento', 'habitat', 'medico'], 5.0)`, `modulos_sem_acesso: []`, `perdas_kwh: 19.2 kWh`, alerta de eficiência ilustrativa de `76%`). Badge lateral discreto `3 km → 5 km (cópia do cenário)`.

- **6E — Escassez (`40/80 kWh`) e Alerta Crítico de Oxigênio (`3:45–4:00` · 15 s):**
  > **E.** Agora simulamos escassez, com quarenta quilowatts-hora disponíveis e uma demanda de oitenta. A produção de oxigênio continua conectada, mas fica sem cobertura energética. É isso que o alerta crítico mostra na tela.
  - **Clipe real:** `clipes/05-escassez.mp4` (opção `5` → `escassez` + `0` sair) — destacar `rota_medico: (['armazenamento', 'controle', 'medico'], 3.0)` (rede nominal preservada), `modulos_sem_acesso: []` (`oxigenio` conectado), `energia_disponivel_kwh: 40.0 kWh`, `demanda_kwh: 80.0 kWh`, `modulos_atendidos: ['controle', 'habitat', 'medico']` (`35 kWh`), `perdas_kwh: 1.47 kWh`, e sublinhar **`ALERTA CRÍTICO: falta de cobertura energética para o módulo essencial oxigenio (demanda de 15 kWh).`**.

---

### Bloco 07 — Fechamento
- **Tempo:** `4:00–4:15` (**15 s**) · **Enquadramento:** Retorno suave de Guilherme para tela cheia → cartão final limpo com hold estático de **2 s**.
- **Transição de entrada (`4:00`):** **Vetor reservado `Upward` (elevação)** — o diagnóstico validado do terminal sobe para a síntese final.
- **Movimento sustentado:** *Staged reveals* curto → aterrissagem limpa + *hold* final imóvel de 2,0 s.
- **Áudio:** Voz limpa + resolução da cama musical com *fade-out* limpo até `4:15`.

**Fala pronta (Guilherme):**
> Com o SIGIC, conseguimos ver onde a rede tem redundância, onde uma falha pode isolar um módulo e quais decisões de energia exigem intervenção. Obrigado por assistir à apresentação do Grupo 34!

**Notas de tela (HyperFrames):**
- `4:00–4:09`: Retorno ao apresentador + faixa limpa com os 3 eixos da conclusão (`Redundância` · `Isolamento Crítico` · `Intervenção Humana`).
- `4:09–4:15`: Cartão final enxuto (`SIGIC · Aurora Siger`, `FIAP PBL — Fase 4 · Grupo 34`), estático nos últimos 2 segundos.

---

## 4. Direção em HyperFrames (Plano Técnico para `video/`)

### 4.1 Contrato de Render e Arquitetura do Projeto

- **Resolução e taxa:** `1920×1080`, `30 fps`, duração cravada em `data-duration` igual ao corte real da voz (alvo `~255 s`, teto absoluto `300 s`).
- **Estrutura de arquivos prevista na montagem:**
  - `video/index.html` — composição raiz (hosts de cena, mídias `<video>` e faixas `<audio id="...">`; variáveis em `data-var-text` / CSS vars).
  - `video/compositions/scene-01-abertura.html` ... `video/compositions/scene-07-fechamento.html` — uma sub-composição por bloco.
  - `video/SPEC.md` — especificação quadro a quadro sincronizada com os timestamps reais do bruto do Guilherme.
  - `video/assets/` — mídia local de trabalho (fora do Git público).
- **Zonas seguras:** gráficos dentro dos **90% action-safe**; títulos, legendas e linhas críticas do terminal dentro dos **80% title-safe**.
- **Regras de contrato HyperFrames:**
  - Nenhuma mutação de `display`/`visibility`/`autoAlpha` diretamente em `.clip` (sempre animar elemento filho).
  - Nenhuma animação via `left`/`top`/`width`/`height` (somente transforms GPU via GSAP com timelines pausadas em `window.__timelines["<id>"]`).
  - Mídias `<video>` com keyframe regular (`-g 30`) para seek preciso quadro a quadro; áudio normalizado para **-16 a -14 LUFS** e **≤ -1 dBTP**.

### 4.2 Continuidade Visual Planejada entre Cortes (Vector Ledger)

| Corte | Tempo est. | Saída → Entrada | Vetor | Técnica | Elemento Portador (*Carrier*) |
| --- | --- | --- | --- | --- | --- |
| S1→S2 | `0:30` | Bloco 01 → Bloco 02 | **LEFT** (corrente) | `cut-the-curve` | Os 8 nós da colônia deslizando para o palco do grafo |
| S2→S3 | `1:08` | Bloco 02 → Bloco 03 | **LEFT** (corrente) | `cut-the-curve` | O grafo ponderado em `km` permanece no quadro e inicia BFS |
| S3→S4 | `1:46` | Bloco 03 → Bloco 04 | **LEFT** (corrente) | `cut-the-curve` | Rótulo `km (Dijkstra)` se desdobra para o eixo `kWh (Perdas)` |
| S4→S5 | `2:22` | Bloco 04 → Bloco 05 | **LEFT** (corrente) | `cut-the-curve` | Redução `8,00 → 7,68 kWh` alimenta o pilar Ambiental (E) |
| S5→S6 | `2:55` | Bloco 05 → Bloco 06 | **Z-forward** (reservado) | `zoom-through` / morph | **Rota `armazenamento → controle → medico (3 km)` atravessa o corte e vira barra-elo no topo do terminal real** |
| S6→S7 | `4:00` | Bloco 06 → Bloco 07 | **Upward** (reservado) | `cut-the-curve` (Y+) | Diagnóstico do terminal eleva-se para o fechamento integrado |

- **Anti-padrões banidos:** zero crossfades entre cenas, zero *idle wobble* (`float`/`breathe`/`pulse`), zero `bounce.out`/`elastic.out`, zero troca de direção sem causa visível e zero títulos se mexendo após aterrissar.

---

## 5. Pacote de Captura Real do Terminal (Verificado no SHA `df353507`)

Todas as 6 tomadas do Bloco 06 já foram gravadas em tela isolada XTerm (`1920×1080`, `30 fps`, H.264 sem áudio, prompt `$ `, UTF-8) diretamente sobre a extração limpa do commit `df353507f1d80d2f6e574f73f5fda78a814f883b`:

| Bloco | Clipe real (`gravacao-df353507...`) | Opção do menu | Conteúdo verificado |
| --- | --- | --- | --- |
| **6A** | `clipes/01-rede.mp4` | `1 Rede` | 8 módulos, 8 conexões (`km`), vizinhos diretos e matriz de adjacência `8×8`. |
| **6B** | `clipes/02-consulta.mp4` | `2 Módulo` (`medico`) | 7 atributos reais de `medico` (`consumo_kwh: 9.0`, `prioridade: 1`, `capacidade_kwh: 4.0`, `status: ativo`, `essencial: True`). |
| **6C** | `clipes/03-conectividade.mp4` *(SHA-256 `84ff5ef4...`)* | `3 Conectividade` (`armazenamento`) | BFS, DFS e 4 conexões críticas com destaque para `controle — oxigenio: oxigenio (essencial)` (7,43 s, GOP 30, 3 s de hold). |
| **6D (1)** | `clipes/03-rota-3-km.mp4` | `4 Rota` (`armazenamento` → `medico`) | `Rota: armazenamento -> controle -> medico \| distância: 3 km`. |
| **6D (2)** | `clipes/04-falha-5-km.mp4` | `5 Simular` (`falha`) | Falha `controle–medico`, desvio via `habitat` (`5 km`), `modulos_sem_acesso: []`, perda `19,2 kWh` (`76%`). |
| **6E** | `clipes/05-escassez.mp4` | `5 Simular` (`escassez`) + `0 Sair` | `40 kWh` disp. / `80 kWh` demanda, `35 kWh` alocados (`controle`, `habitat`, `medico`), `oxigenio` conectado (`modulos_sem_acesso: []`) com alerta crítico energético, rota nominal `3 km` preservada. |
| **Contínuo** | `terminal-sigic.mp4` *(SHA-256 `e23053e1...`)* | `1`, `2`, `4`, `5 falha`, `5 escassez`, `0` | Gravação contínua de 40,73 s com log bruto e `SHA256SUMS` verificados. |

---

## 6. Mídias e Insumos para a Etapa de Montagem (`video/`)

> **Atenção:** a edição final em HyperFrames **não** usará mídia simulada nem números inventados. Os brutos e MP4s ficam localmente em `video/assets/` (fora do Git público):

| # | Insumo | Origem | Status | Observações |
| --- | --- | --- | --- | --- |
| 1 | Gravação do apresentador (`guilherme_apresentacao.mp4` ou `bloco01`…`bloco07`) | Guilherme (a partir de `docs/video/falas_gravacao.md`) | **Aguardando bruto** | 16:9, 1080p, 30 fps, áudio limpo, 2 s de silêncio nas pontas. Enviar fora do repo público. |
| 2 | Capturas reais do terminal (`terminal-sigic.mp4` + 6 clipes em `clipes/`) | Frente Captura (`df353507`) | **Prontas e verificadas** | Todos os 6 trechos 6A–6E conferidos (incluindo `03-conectividade.mp4`, SHA-256 `84ff5ef4...`). |
| 3 | Saídas reais de texto (`df353507`) | `main` (`df353507f1d80d2f6e574f73f5fda78a814f883b`) | **Validado** | 46 testes aprovados e transcrições conferidas byte a byte. |
| 4 | Mapa ponderado final (`rede_colonia.pdf`) | `#6` (Davi) | **Aguardando confirmação final** | Conferir página 1 sem sobreposição de etiquetas antes do render final. |
| 5 | Resumo ESG / Governança (`docs/esg.md`) | `#7` (Lorenzo, PR #26 `6748eeb`) | **Sincronizado** | Nome oficial SIGIC e números 100% alinhados. |
| 6 | Trilha sonora instrumental neutra (livre de direitos) | Opcional / local | **Opcional** | Volume ~0,14 sob a voz; sem música forçada caso não haja faixa aprovada. |

---

## 7. Checklist de Validação Antes da Entrega para `#9`

- [x] **Coerência de versão (roteiro e capturas):** falas idênticas ao documento entregue ao Guilherme e 6 clipes reais validados no commit `df353507f1d80d2f6e574f73f5fda78a814f883b` da `main` (46 testes aprovados).
- [ ] **Coerência de versão (vídeo final):** gravação do apresentador + capturas + mapa final da mesma versão entregue em `#10`.
- [ ] **Cobertura completa:** infraestrutura (8 módulos), estruturas e grafo, BFS/DFS/conexões críticas/Dijkstra, modelagem matemática (`L(x)`, `8,00 → 7,68 kWh`), ESG/prioridades/governança e demonstração real (6A–6E).
- [ ] **Verificação HyperFrames:** `npx hyperframes check --json` sem erros, `npx hyperframes snapshot --review` inspecionado (legibilidade do terminal, ausência de sobreposição com PiP e zonas seguras 90%/80%).
- [ ] **Áudio e duração:** verificado via `npx hyperframes audio <video.mp4> --json` (loudness `-16` a `-14 LUFS`, pico `≤ -1 dBTP`, sem clipping) e duração final **≤ 5:00** (alvo `~4:15`).
- [ ] **Privacidade:** nenhum dado pessoal, bruto de câmera, chave ou link não listado exposto no repositório público.
- [ ] **Handover para `#9`:** MP4 final + notas de conferência entregues para publicação como **Não listado** no YouTube e geração de `link_video.txt` para `#10`.
