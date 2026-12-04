# Sustentabilidade, Prioridades de Suporte à Vida e Governança (ESG) — SIGIC / Aurora Siger

**Referência:** Issue `#7` (Enunciado 1.6 e 2.1) · Grupo 34 — Colônia Aurora Siger.  
**Escopo:** Relacionar as decisões ambientais (E), sociais (S) e de governança (G) a resultados observáveis do Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia (SIGIC), distinguindo explicitamente o que é **resultado simulado/verificado no código** do que são **melhorias operacionais ou de engenharia propostas**.

> **Aviso de escopo didático:** Todos os parâmetros de consumo, capacidade de armazenamento, distâncias e coeficientes de perda utilizados no SIGIC são **dados sintéticos e didáticos**, construídos para demonstrar algoritmos de grafos, otimização de perdas e tomada de decisão em smart grid. Eles **não representam medições físicas reais** nem comprovam viabilidade elétrica ou econômica de uma colônia real.

---

## Fontes Técnicas Conferidas

Os indicadores deste documento foram conferidos diretamente contra a execução real do SIGIC integrado (`python3 codigo_fonte.py` e chamadas diretas aos módulos em Python 3.11) e os artefatos listados abaixo:

| Frente | Issue / PR | SHA conferido | Artefato principal | Status na conferência |
| --- | --- | --- | --- | --- |
| Contratos e menu | `#1` / PR `#24` | `0bf985fb6a5ee6e16e10ee65813ed7626335d651` | `codigo_fonte.py`, `docs/contratos.md` | Verificado |
| Dados e topologia nominal | `#2` / PR `#21` | `71edcd4b49b215dcb8c8aa5040f4fa31891faa65` | `arquivos_auxiliares/dados.py` | Verificado (integrado em `main`) |
| Exploração e criticidade | `#3` / PR `#22` | `c680ae0d996659ee9d8b4c4f598011080989f565` | `arquivos_auxiliares/exploracao.py` | Verificado (integrado em `main`) |
| Caminho mínimo (Dijkstra) | `#4` / PR `#20` | `91f1f4ad02341419507a6c19da2bb3be61767c3e` | `arquivos_auxiliares/rotas.py` | Verificado (integrado em `main`) |
| Modelo de perdas energéticas | `#5` / PR `#23` | `68683e94f50f9184082b29f28c2b13a2e75f8c02` | `arquivos_auxiliares/energia.py` | Verificado (integrado em `main`) |
| Simulação de cenários | `#8` / PR `#28` | `d6301eb168e6f9a41c01f7bda25c5052319dd945` | `arquivos_auxiliares/cenarios.py`, `docs/cenarios.md` | Verificado (integrado em `main`; execução real reproduzida) |

---

## 1. Pilar Social (S): Prioridade de Suporte à Vida e Base da Rede

Na modelagem nominal de `#2` (`arquivos_auxiliares/dados.py`, SHA `71edcd4`), a colônia Aurora Siger é composta por **8 módulos** com IDs fixos, consumo energético expresso em **kWh por intervalo simulado**, capacidade de armazenamento em **kWh** e prioridade numérica onde **menor número é atendido primeiro**.

### 1.1 Mapa de Módulos, Cargas e Justificativa Socio-Operacional

| ID | Módulo | Consumo (kWh/intervalo) | Prioridade | Capacidade local (kWh) | Essencial (`#2`) | Justificativa de prioridade |
| --- | --- | ---: | :---: | ---: | :---: | --- |
| `habitat` | Habitação | 18,0 | 1 | 5,0 | Sim | Abrigo coletivo, pressurização e controle térmico da população. |
| `oxigenio` | Produção de oxigênio | 15,0 | 1 | 4,0 | Sim | Manutenção da atmosfera respirável; falha gera risco letal imediato. |
| `medico` | Suporte médico | 9,0 | 1 | 4,0 | Sim | Equipamentos vitais, triagem e resposta a emergências clínicas. |
| `controle` | Controle | 8,0 | 1 | 3,0 | Sim | Monitoramento da smart grid, telemetria, proteção e manobra de rotas; atua também como vértice de articulação para `oxigenio` e `comunicacao`. |
| `comunicacao` | Comunicação | 6,0 | 2 | 2,0 | Não | Coordenação interna/externa de incidentes e envio de alertas operacionais. |
| `armazenamento` | Armazenamento de energia | 2,0 | 2 | 150,0 | Não | Consumo auxiliar do banco central de baterias (150,0 kWh), indispensável à gestão de despacho. |
| `agricultura` | Agricultura | 12,0 | 3 | 2,0 | Não | Segurança alimentar de médio prazo; suporta interrupções curtas melhor que suporte atmosférico ou clínico. |
| `laboratorio` | Laboratório | 10,0 | 4 | 2,0 | Não | Pesquisa e ensaios; carga totalmente adiável em contingência sem risco imediato à vida. |
| **Total** | **8 módulos** | **80,0** | **1 a 4** | **172,0** | **4 essenciais** | **Núcleo P1 = 50,0 kWh (62,5% da carga total)** |

### 1.2 Faixas Acumuladas de Demanda (Dados Reais de `#2`)

- **Prioridade 1 — Núcleo Essencial (`habitat`, `oxigenio`, `medico`, `controle`):** **50,0 kWh/intervalo** (62,5% da demanda total). Nenhum desses módulos pode ser desligado antes de esgotar completamente o corte das prioridades 4, 3 e 2; em `#8`, enquanto houver déficit essencial, todas as cargas não essenciais são suspensas.
- **Prioridade 1 + 2 (adiciona `armazenamento` e `comunicacao`):** **58,0 kWh/intervalo** (+8,0 kWh). Garante suporte à vida, monitoramento e coordenação de emergência.
- **Prioridade 1 + 2 + 3 (adiciona `agricultura`):** **70,0 kWh/intervalo** (+12,0 kWh). Preserva a produção de alimentos da colônia.
- **Operação Nominal Plena (P1 a P4, adiciona `laboratorio`):** **80,0 kWh/intervalo** (+10,0 kWh).

A inclusão de `controle` como `essencial=True` em `#2` é tecnicamente consistente com a topologia: além de operar o monitoramento da smart grid, a remoção de `controle` desconecta `oxigenio` e `comunicacao` do banco central de energia.

---

## 2. Pilar Ambiental (E): Redução de Perdas, Uso Responsável do Armazenamento e Expansão com Redundância

### 2.1 Redução de Perdas e Desperdício Energético

Um princípio central do contrato do SIGIC (`#1`, `#4`, `#5`) é que **menor distância física (km) e menor perda energética (kWh) são indicadores distintos**:

- **Dijkstra (`#4`, `91f1f4a`)** minimiza a soma de distâncias não negativas em **km** na malha nominal não dirigida. Entre `armazenamento` e `medico`, identifica:
  - **Rota A (menor distância):** `armazenamento → controle → medico` = `1,0 + 2,0` = **3,0 km**.
  - **Rota B (alternativa disjunta):** `armazenamento → habitat → medico` = `2,0 + 3,0` = **5,0 km**.
- **Otimização de perdas (`#5`, `68683e9`)** minimiza a função convexa didática **L(x) = a·x² + b·(D − x)²** (em **kWh**) ao dividir uma energia de entrada `D` (em kWh por intervalo) entre duas rotas independentes disponíveis (sem trechos compartilhados), sujeitas a capacidades `C_A` e `C_B`.

Para o caso-base paramétrico documentado em `#5` (`D = 100,0 kWh`, `a = 0,002 /kWh`, `b = 0,003 /kWh`, sem gargalo de capacidade):

| Estratégia de despacho (`D = 100,0 kWh`) | Fluxo Rota A (kWh) | Fluxo Rota B (kWh) | Perda L(x) (kWh) | Energia líquida ilustrativa D − L (kWh) | Comparação com o ótimo |
| --- | ---: | ---: | ---: | ---: | --- |
| **Divisão ótima (`otimizar_perdas`)** | **60,0** | **40,0** | **12,0** | **88,0** | Referência mínima (ponto estacionário `x* = bD/(a+b)`) |
| Divisão de referência (50/50) | 50,0 | 50,0 | 12,5 | 87,5 | +0,5 kWh de perda (**economia de 4,0%** no ótimo) |
| Restrição de capacidade (`C_A = 40 kWh`, teste `#5`) | 40,0 | 60,0 | 14,0 | 86,0 | +2,0 kWh de perda (+16,7%) por gargalo físico |
| Rota única A (100% no menor caminho em km) | 100,0 | 0,0 | 20,0 | 80,0 | +8,0 kWh de perda (+66,7%); mostra que Dijkstra ≠ perda mínima |
| Rota única B (100% na alternativa — falha de A) | 0,0 | 100,0 | 30,0 | 70,0 | +18,0 kWh de perda (+150,0%); mostra o custo energético da perda de redundância |

Aplicado na simulação integrada de cenários (`#8`, `d6301eb`) sobre a **energia efetivamente alocada** em cada cenário da colônia (com os mesmos coeficientes sintéticos `a = 0,002/kWh` e `b = 0,003/kWh`), o modelo reproduz o mesmo ganho relativo de **4,0%** sobre a referência 50/50 nos cenários abaixo, em que ambas as rotas estão ativas e a divisão ótima de 60/40 é viável:

- **Nominal (`80,0 kWh` alocados, divisão `48,0 / 32,0 kWh`):** perda ilustrativa de **7,68 kWh** vs **8,0 kWh** na referência 50/50 (**economia de 0,32 kWh**; eficiência ilustrativa de **90,4%** vs 90,0%).
- **Falha `controle–medico` (`80,0 kWh` concentrados na rota B):** perda ilustrativa sobe para **19,2 kWh** (+150% frente ao nominal; eficiência ilustrativa cai para **76,0%**).
- **Escassez moderada (`60,0 kWh` disponíveis → `58,0 kWh` alocados, divisão `34,8 / 23,2 kWh`):** perda ilustrativa de **4,0368 kWh** vs **4,205 kWh** (economia de **0,1682 kWh**; eficiência ilustrativa de **93,04%** vs 92,75%).
- **Escassez severa padrão (`40,0 kWh` disponíveis → `35,0 kWh` alocados, divisão `21,0 / 14,0 kWh`):** perda ilustrativa de **1,47 kWh** vs **1,53125 kWh** (economia de **0,06125 kWh**; eficiência ilustrativa de **95,8%** vs 95,625%).

**Medidas concretas de redução de perdas e desperdício:**

1. **Balanceamento entre rotas redundantes:** sempre que houver dois corredores independentes com capacidade disponível, dividir a carga segundo o mínimo analítico de `#5` (`x* = bD/(a+b)` limitado ao intervalo `[max(0, D − C_B), min(D, C_A)]`), evitando a concentração quadrática de perdas em um único alimentador.
2. **Corte escalonado de cargas adiáveis:** em intervalos com disponibilidade abaixo de 80,0 kWh, desconectar primeiro `laboratorio` (10,0 kWh, P4) e depois `agricultura` (12,0 kWh, P3), reduzindo desperdício de reserva central em atividades não urgentes.
3. **Unidade única e auditoria energética:** manter todos os balanços estritamente em **kWh por intervalo simulado** (energia disponível, demanda, perdas e energia líquida ilustrativa), impedindo decisões distorcidas por mistura de unidades (kW, kWh e km).

### 2.2 Uso Responsável do Armazenamento

Nos dados nominais de `#2`, a colônia dispõe de **150,0 kWh** no módulo `armazenamento` e **22,0 kWh** distribuídos em reservas locais nos demais sete módulos (**172,0 kWh** totais), sendo **16,0 kWh** nos quatro módulos essenciais (`habitat` 5,0; `oxigenio` 4,0; `medico` 4,0; `controle` 3,0).

**Políticas operacionais propostas (separadas do estado simulado atual):**

- **Reserva estratégica protegida para P1 (proposta):** manter um piso operacional de **50,0 kWh** no banco central (`33,3%` de 150,0 kWh) reservado exclusivamente para sustentar ao menos **1 intervalo integral** dos quatro módulos essenciais em caso de colapso de geração. Cargas P3 e P4 ficam impedidas de drenar o banco abaixo desse piso.
- **Preservação dos buffers locais para isolamento súbito (proposta):** não utilizar a capacidade local (`capacidade_kwh`) de `habitat`, `oxigenio`, `medico` e `controle` para nivelamento rotineiro de carga; esses 16,0 kWh devem permanecer íntegros para transições de falha de conexão.
- **Alerta de autonomia local limitada (observação sobre `#2`):** o buffer local de `oxigenio` (`4,0 kWh`) frente ao seu consumo nominal (`15,0 kWh/intervalo`) representa apenas **26,7% de um intervalo** sem racionamento. Para `habitat` (`5,0 / 18,0`), representa **27,8%**; para `controle` (`3,0 / 8,0`), **37,5%**; para `medico` (`4,0 / 9,0`), **44,4%**. Logo, o armazenamento local ganha minutos de transição, mas **não substitui redundância topológica**.
- **Controle de ciclos de descarga:** limitar descargas profundas repetitivas evitando alimentar cargas não essenciais durante episódios de déficit energético, preservando a vida útil das baterias.

### 2.3 Critérios Objetivos para Expansão com Redundância

Executando `conexoes_criticas(construir_grafo(), 'armazenamento')` (`#3`, SHA `c680ae0`) sobre a malha nominal de `#2` (SHA `71edcd4`, 8 vértices e 8 arestas com um único ciclo `armazenamento–controle–medico–habitat`), o sistema identifica exatamente **4 conexões críticas (pontes)**:

| Aresta crítica (km) | Módulos isolados em caso de falha | Demanda isolada (kWh) | Afeta essencial? | Severidade ESG |
| --- | --- | ---: | :---: | --- |
| `controle–oxigenio` (2,0 km) | `['oxigenio']` | 15,0 | **Sim (P1)** | **Crítica (suporte à vida)** |
| `comunicacao–controle` (1,0 km) | `['comunicacao']` | 6,0 | Não (P2) | **Alta (telemetria/alertas)** |
| `agricultura–habitat` (2,0 km) | `['agricultura', 'laboratorio']` | 22,0 | Não (P3+P4) | **Moderada (alimentação/pesquisa)** |
| `agricultura–laboratorio` (1,0 km) | `['laboratorio']` | 10,0 | Não (P4) | **Baixa (pesquisa adiável)** |

Além das 4 pontes, `controle` é um **vértice de articulação**: sua retirada para manutenção (removendo as 4 arestas incidentes em uma cópia) isola simultaneamente `comunicacao` e `oxigenio` (`modulos_sem_acesso = ['comunicacao', 'controle', 'oxigenio']`), enquanto `medico` permanece atendido pela rota redundante `armazenamento → habitat → medico` (5,0 km).

**Critérios para aprovar obras de expansão da malha (propostas de melhoria):**

1. **Critério 1 — Redundância N-1 obrigatória para módulos essenciais (P1):** nenhum módulo com `essencial=True` pode permanecer com grau 1 ou dependente de ponte única. **Prioridade máxima de expansão:** instalar ligação redundante para `oxigenio` (ex.: `habitat–oxigenio` ou `medico–oxigenio`), eliminando a ponte `controle–oxigenio` e reduzindo o impacto da manutenção de `controle`.
2. **Critério 2 — Segundo caminho para telemetria (P2):** dotar `comunicacao` de conexão alternativa (ex.: `armazenamento–comunicacao` ou `habitat–comunicacao`) para preservar monitoramento e coordenação de emergência caso `controle` saia de operação.
3. **Critério 3 — Duplo ganho (confiabilidade + eficiência de perdas):** priorizar novas arestas que simultaneamente zerem pontes em `conexoes_criticas()` e habilitem pares de rotas independentes para divisão de fluxo em `#5`, evitando rotas de alto desperdício em contingência.
4. **Critério 4 — Proporcionalidade socioambiental em P3/P4:** postergar redundância física para `agricultura` e `laboratorio` até a eliminação de pontos únicos de falha em P1 e P2, minimizando consumo de cabos, materiais e intervenção ambiental.

---

## 3. Comparação de Falha, Manutenção e Escassez com Topologia e Saídas Observadas

### 3.1 Quadro Comparativo de Cenários (Execução Real Verificada em `#8`)

| Cenário | Fonte / Status | Impacto topológico observado (`#2` + `#3` + `#4` + `#8`) | Impacto energético / atendimento observado (`#2` + `#5` + `#8`) | Ação ESG e operacional exigida |
| --- | --- | --- | --- | --- |
| **Nominal (`'nominal'`)** | Verificado (`#2`, `#3`, `#4`, `#5`, `#8`) | 8/8 módulos alcançáveis (`modulos_sem_acesso = []`); `rota_medico = (['armazenamento', 'controle', 'medico'], 3.0)`. | Disponível **150,0 kWh** vs demanda **80,0 kWh**; 8/8 atendidos (`80,0 kWh` alocados), `modulos_impactados = []`, `alertas = []`. Perda ilustrativa **7,68 kWh** vs **8,0 kWh** (ref. 50/50; economia de **0,32 kWh** / 4,0%; eficiência **90,4%** vs 90,0%). | Operação padrão com monitoramento contínuo e preservação da reserva estratégica proposta. |
| **Falha redundante (`'falha'` — ligação `controle–medico` indisponível)** | Verificado em cópia (`#2`, `#3`, `#4`, `#5`, `#8`) | Nenhum módulo isolado (`modulos_sem_acesso = []`); `rota_medico` recalculada para `(['armazenamento', 'habitat', 'medico'], 5.0)` (+2,0 km / +66,7%). | Disponível **150,0 kWh** vs demanda **80,0 kWh**; 8/8 atendidos (`80,0 kWh` alocados), `modulos_impactados = []`. Sem rota A, o fluxo concentra-se na rota B com perda ilustrativa de **19,2 kWh** (+150% frente ao nominal; eficiência **76,0%**). Emite 2 alertas (rota alternativa em 5 km e perda da rota A). | Reroteamento automático com aviso de aumento de distância/perda, restrição de cargas P4 se houver gargalo e ordem de reparo prioritário. |
| **Falha crítica (`aresta_removida=('controle', 'oxigenio')`)** | Verificado em cópia (`#2`, `#3`, `#8`) | `conexoes_criticas` e `simular` isolam **`oxigenio`** (`modulos_sem_acesso = ['oxigenio']`); `rota_medico` mantida em **3,0 km**. | Atende 7/8 módulos (**65,0 kWh** alocados); impacta `['oxigenio']` (**15,0 kWh**, buffer local de apenas **4,0 kWh** ≈ 26,7% de um intervalo). Perda ilustrativa sobre `65,0 kWh`: **5,07 kWh** (ref. `5,28125 kWh`, eficiência **92,2%**). Emite **`ALERTA CRÍTICO: módulo essencial sem acesso à rede: oxigenio.`** | **Alerta crítico imediato**, acionamento do buffer local, intervenção humana obrigatória, plano de contingência atmosférica e reparo emergencial. |
| **Manutenção de nó (`modulo_manutencao='controle'`)** | Verificado em cópia (`#2`, `#3`, `#4`, `#8`) | Remove arestas incidentes em cópia sem alterar a rede nominal; `modulos_sem_acesso = ['comunicacao', 'controle', 'oxigenio']`; `rota_medico` desviada via `habitat` (**5,0 km**). | Atende 5 módulos (`habitat`, `medico`, `armazenamento`, `agricultura`, `laboratorio` = **51,0 kWh** alocados); isola **23,0 kWh** essenciais (`controle` 8,0 + `oxigenio` 15,0) + `comunicacao` (6,0 kWh). Perda na rota B: **7,803 kWh** (eficiência **84,7%**); emite alertas críticos para `controle` e `oxigenio`, alerta para `comunicacao` e perda da rota A. | Manutenção programada em `controle` só pode ocorrer com janela aprovada, suporte auxiliar local para `oxigenio` e canal reserva para `comunicacao`. |
| **Escassez moderada (`energia_disponivel_kwh = 60.0`)** | Verificado (`#2`, `#5`, `#8`) | Malha nominal íntegra (`modulos_sem_acesso = []`); `rota_medico = (['armazenamento', 'controle', 'medico'], 3.0)`. | Disponível **60,0 kWh** vs demanda **80,0 kWh**: atende integralmente P1 (50,0 kWh) + P2 (8,0 kWh) = **58,0 kWh** alocados (`modulos_atendidos = ['controle', 'habitat', 'medico', 'oxigenio', 'armazenamento', 'comunicacao']`); impacta `['agricultura', 'laboratorio']` (**22,0 kWh**). Perda ilustrativa sobre `58,0 kWh`: **4,0368 kWh** vs **4,205 kWh** (economia **0,1682 kWh**; eficiência **93,04%** vs 92,75%). Emite 1 alerta informativo de escassez (**sem alerta crítico essencial**). | Corte transparente de P4 e P3; registro em log de decisão; essenciais 100% preservados. |
| **Escassez severa / crítica — padrão `'escassez'` (`40,0 kWh` disponíveis)** | Verificado (`#2`, `#5`, `#8`) | Malha nominal íntegra (`modulos_sem_acesso = []`; `oxigenio` permanece conectado); `rota_medico = (['armazenamento', 'controle', 'medico'], 3.0)`. | Disponível **40,0 kWh** vs demanda **80,0 kWh** (`< 50,0 kWh` de P1): pela ordem determinística `(essencial, prioridade, id)`, atende **`['controle', 'habitat', 'medico']`** (**35,0 kWh** alocados) e impacta **`['oxigenio', 'armazenamento', 'comunicacao', 'agricultura', 'laboratorio']`**. Emite **`ALERTA CRÍTICO: falta de cobertura energética para o módulo essencial oxigenio (demanda de 15 kWh).`** (alerta energético com o módulo ainda conectado, distinto do isolamento físico na ponte `controle–oxigenio`) e suspende todas as cargas não essenciais enquanto houver déficit essencial. Perda ilustrativa sobre `35,0 kWh`: **1,47 kWh** vs **1,53125 kWh** (economia **0,06125 kWh**; eficiência **95,8%** vs 95,625%). | **Alerta crítico obrigatório de falta de cobertura essencial**, acionamento controlado da reserva/buffers locais e **intervenção humana imediata** (proibido corte autônomo entre módulos P1). |

> **Nota metodológica sobre a execução real de `#8` (`arquivos_auxiliares/cenarios.py`, SHA `d6301eb`):** Na implementação integrada, `simular(grafo, modulos, cenario)` aloca demandas fixas (`consumo_kwh`) diretamente frente a `energia_disponivel_kwh` — priorizando essenciais e suspendendo integralmente cargas não essenciais sempre que houver déficit essencial — e estima as perdas ilustrativas **separadamente sobre a energia alocada** (`80,0 kWh` em `nominal`/`falha`, `58,0 kWh` em `60 kWh` e `35,0 kWh` em `40 kWh`), conforme `docs/cenarios.md`. Em `40,0 kWh`, o atendimento a `controle`, `habitat` e `medico` com descobertura de `oxigenio` resulta do desempate determinístico por ID dentro de P1 no código; por governança (Seção 4.4, Gatilho 3), esse resultado é **diagnóstico de alerta**, nunca decisão autônoma para desligar suporte respiratório.

### 3.2 Procedimento Operacional Padrão

**Quando uma conexão fica indisponível (ou um módulo entra em manutenção):**

1. **Simular em cópia isolada:** remover apenas a aresta falhada (ou as arestas incidentes ao módulo em manutenção) em uma cópia do grafo, preservando integralmente a topologia nominal.
2. **Diagnosticar alcance e rotas:** executar `bfs` (alcance a partir de `armazenamento`) e `dijkstra` para módulos afetados (especialmente `medico` e demais P1).
3. **Classificar severidade:**
   - Se houver rota alternativa (ex.: falha em `controle–medico`), reconfigurar fluxo pela rota alternativa, recalcular perdas considerando capacidade reduzida e emitir alerta de perda de redundância.
   - Se houver isolamento de módulo essencial (ex.: falha em `controle–oxigenio` ou manutenção de `controle`), emitir alerta crítico, acionar buffers locais e escalar imediatamente para o operador humano e a equipe de campo.
4. **Registrar e restaurar:** documentar causa, duração e impacto no log auditável; reintegrar a ligação à malha nominal somente após teste de segurança pela equipe de manutenção.

**Quando a energia disponível é insuficiente (escassez):**

1. **Apurar disponibilidade na mesma unidade (kWh/intervalo):** confrontar a energia disponível contra a demanda dos módulos ativos e alcançáveis (no modelo didático atual de `#8`, a alocação usa demandas fixas e estima perdas separadamente sobre a energia alocada; em operação real futura, deve considerar o saldo líquido já descontadas perdas físicas).
2. **Aplicar atendimento por prioridade crescente (menor número primeiro):** atender P1 (50,0 kWh) → P2 (8,0 kWh) → P3 (12,0 kWh) → P4 (10,0 kWh), descartando na ordem inversa (`laboratorio` → `agricultura` → P2) e suspendendo qualquer carga não essencial enquanto persistir déficit em P1.
3. **Verificar limiar de segurança vital:** se a energia disponível não cobrir integralmente os módulos com `essencial=True` (< 50,0 kWh na base nominal, como no cenário padrão de `40,0 kWh`), disparar `ALERTA CRÍTICO` de cobertura essencial e transferir a decisão de racionamento interno de P1 ao operador humano com suporte do Comitê de Prioridades.

---

## 4. Pilar de Governança (G): Papéis Humanos, Revisão de Prioridades e Trilha Auditável

### 4.1 Responsáveis Humanos (Papéis Institucionais)

Para evitar personalização indevida e preservar transparência institucional (sem exposição de dados pessoais), a governança do SIGIC é atribuída a **papéis formais**:

| Papel humano | Responsabilidade principal | Periodicidade / Gatilho | Artefato de evidência |
| --- | --- | --- | --- |
| **Operador de Sala de Controle (Smart Grid)** | Monitorar indicadores do SIGIC, executar simulações em cópia, confirmar reroteamentos e autorizar manobras de contingência. | Contínuo (por intervalo operacional e em todo alerta). | Registro de evento e confirmação de manobra. |
| **Comitê Técnico-Social de Prioridades** *(Engenharia Elétrica, Suporte Médico/Vida e Gestão de Habitat)* | Definir e revisar `prioridade`, o atributo `essencial`, os pisos de reserva do `armazenamento` e os critérios de corte em escassez. | Periódica (por ciclo operacional) e extraordinária após qualquer incidente P1/P2. | Ata de revisão + PR versionado de atualização de `MODULOS`/política. |
| **Auditor de Governança e Segurança Operacional** | Auditar aderência entre política vigente, alertas do SIGIC e decisões humanas; validar planos de expansão N-1 e relatórios pós-incidente. | Mensal / pós-incidente crítico. | Relatório de auditoria e lista de ações corretivas. |
| **Equipe de Manutenção e Campo** | Executar reparos físicos em arestas/módulos, gerenciar janelas de manutenção e certificar retorno seguro ao status `ativo`. | Sob demanda / janela programada. | Ordem de serviço encerrada e laudo de reintegração. |

### 4.2 Processo de Revisão de Prioridades

1. **Proposta fundamentada:** qualquer alteração na tabela de prioridades, no atributo `essencial` ou nos limites de reserva requer justificativa técnica e social documentada (impacto em kWh e em suporte à vida).
2. **Simulação prévia obrigatória:** testar a mudança em cópia dos cenários (`nominal`, `falha`, `escassez`) verificando que o núcleo vital (`habitat`, `medico`, `oxigenio` e `controle` conforme topologia) mantém precedência.
3. **Aprovação colegiada e versionamento:** revisão por pares no Comitê Técnico-Social e registro em controle de versão (commit/PR com histórico de autoria e data), garantindo rastreabilidade entre o código executado e a política aprovada.

### 4.3 Registro Auditável de Motivos de Decisão

Toda decisão operacional relevante — seja seguir a recomendação do SIGIC ou aplicar exceção (*override*) humana — deve gerar um registro estruturado contendo os campos mínimos abaixo:

- **`id_evento` e `timestamp_intervalo`**: identificação única do incidente e intervalo simulado/operacional.
- **`versao_sistema`**: commit/versão de `codigo_fonte.py`, `MODULOS`, `ARESTAS` e modelo de perdas empregados.
- **`papel_responsavel`**: papel humano que autorizou a ação (ex.: Operador de Sala de Controle).
- **`cenario_e_indicadores`**: tipo de evento (`falha`, `manutencao`, `escassez`), rota calculada (km), módulos sem acesso, energia disponível, demanda e perda estimada (kWh).
- **`recomendacao_sigic` vs. `decisao_executada`**: o que o algoritmo sugeriu e o que foi efetivamente aplicado.
- **`motivo_decisao`**: justificativa objetiva em texto claro (obrigatória especialmente em *overrides* ou racionamento interno).
- **`modulos_impactados` e `revisao_pos_incidente`**: lista de IDs afetados e status de auditoria posterior.

### 4.4 Gatilhos Obrigatórios de Intervenção do Operador (*Human-in-the-Loop*)

O SIGIC atua estritamente como **sistema de apoio à decisão**, nunca como autoridade autônoma sobre vidas humanas. A intervenção humana é **obrigatória** sempre que ocorrer qualquer um destes cinco gatilhos:

1. **Déficit de cobertura essencial:** energia disponível insuficiente para atender integralmente P1 (`< 50,0 kWh` na base nominal, como no cenário padrão de `40,0 kWh`) ou `ALERTA CRÍTICO` de cobertura essencial emitido pela simulação.
2. **Isolamento de módulo essencial:** falha ou manutenção que desconecte `habitat`, `oxigenio`, `medico` ou `controle` (como a ponte `controle–oxigenio`).
3. **Desempate interno entre cargas de mesma prioridade crítica:** em escassez extrema dentro de P1 (ex.: `40,0 kWh`, onde o código desempata por ID e deixa `oxigenio` descoberto), a ordem determinística de código serve apenas para diagnóstico; a alocação real exige decisão explícita do Operador/Comitê.
4. **Manutenção em vértice de articulação ou ponte crítica:** qualquer parada programada em `controle`, `habitat`, `armazenamento` ou nas quatro arestas apontadas por `conexoes_criticas()`.
5. **Conflito entre indicadores operacionais:** quando a rota de menor distância em km (`dijkstra`) conflitar com a estratégia de menor perda em kWh (`otimizar_perdas`) ou com limites físicos de capacidade dos corredores.

---

## 5. Separação: Resultados Simulados vs. Melhorias Propostas e Limitações Didáticas

### 5.1 O Que Já Existe no SIGIC vs. O Que É Proposta de Evolução

| Tema | Resultado simulado / observado no SIGIC atual | Melhoria proposta (fora do código atual) |
| --- | --- | --- |
| **Topologia e criticidade** | Malha nominal de 8 módulos e 8 arestas (`#2`); 4 pontes detectadas por `conexoes_criticas` (`#3`), incluindo `controle–oxigenio`; rota alternativa `armazenamento → habitat → medico` (5,0 km vs 3,0 km, `#4`). | Construção de ligação redundante para `oxigenio` (critério N-1 para P1) e segunda rota para `comunicacao` (P2). |
| **Otimização de perdas** | Função `otimizar_perdas` (`#5`) calcula mínimo convexo em duas rotas independentes (`12,0` vs `12,5 kWh` para `D = 100 kWh`). Integrada em `#8`, gera **7,68 kWh** no nominal (`80 kWh`), **19,2 kWh** em falha `controle–medico`, **4,0368 kWh** em escassez de `60 kWh` (`58 kWh` alocados) e **1,47 kWh** em escassez de `40 kWh` (`35 kWh` alocados). | Fluxo multiponto em malha completa, coeficientes calibrados por medição física, desconto acoplado de perdas na alocação e modelagem de trechos compartilhados. |
| **Armazenamento** | Atributo estático `capacidade_kwh` em `MODULOS` (`150,0 kWh` central + `22,0 kWh` locais), usado em `#8` como disponibilidade nominal do banco central. | Reserva mínima automatizada de 33,3% (`50,0 kWh`) para P1, proteção rígida dos buffers locais e gestão de ciclos/degradação de bateria. |
| **Simulação e alertas** | `simular(grafo, MODULOS, cenario)` em cópia sem mutar a rede nominal (`#1`, `#3`, `#8`) com alertas estruturados no terminal CLI (incluindo `ALERTA CRÍTICO` para `oxigenio` em `40 kWh` e suspensão de não essenciais). | Integração com sensores SCADA/telemetria em tempo real e escalonamento automático de alarmes para a sala de controle. |
| **Governança e auditoria** | Regras e contratos versionados em repositório Git (`docs/contratos.md`, `docs/esg.md`, PRs revisados por pares). | Trilha de auditoria imutável (log persistente assinado por evento), workflow formal de aprovação de *override* e auditorias periódicas automatizadas. |

### 5.2 Limitações Didáticas Transparentes

- **Dados sintéticos:** os valores de consumo (80,0 kWh totais), capacidades (172,0 kWh), distâncias (1,0 a 3,0 km) e coeficientes (`a = 0,002/kWh`, `b = 0,003/kWh`) foram escolhidos para clareza pedagógica e reprodutibilidade, não a partir de medições de campo.
- **Abstração de grafo ponderado:** a rede nominal usa grafo não dirigido com peso único igual à distância em km; não modela impedância complexa, queda de tensão, corrente máxima dinâmica, fator de potência ou fluxo AC/DC.
- **Hipóteses do modelo de perdas (`#5` e `#8`):** `L(x) = a·x² + b·(D − x)²` assume duas rotas totalmente independentes, sem trechos compartilhados, com `D` como energia de entrada e sem impor automaticamente `L ≤ D` fora da faixa fisicamente coerente; em `#8`, as perdas são estimadas separadamente sobre a energia alocada aos módulos atendidos.
- **Escala temporal simplificada:** os balanços representam um intervalo simulado discreto em kWh, sem modelar transientes em segundos ou curva de geração solar/nuclear ao longo de múltiplos ciclos.
- **Execução local didática:** o sistema roda em CLI com Python 3.11 e biblioteca padrão apenas (`python3 codigo_fonte.py`), sem atuação física em disjuntores ou relés reais.

---

## 6. Resumo Demonstrável para o Vídeo (`#9` / `#11`) e Entrega para o PDF (`#10`)

### 6.1 Pontos-Chave para a Apresentação em Vídeo (sugestão de 35–45 segundos)

1. **Prioridade social comprovada na simulação real (`#2` + `#8`):** dos **80,0 kWh** nominais da Aurora Siger, **50,0 kWh (62,5%)** pertencem aos quatro módulos essenciais de Prioridade 1 (`controle`, `habitat`, `medico` e `oxigenio`). Com **60 kWh** disponíveis, o SIGIC atende P1 + P2 (**58 kWh** alocados; perda ilustrativa **4,0368 kWh**) e corta apenas `agricultura` e `laboratorio`. Na escassez severa padrão de **40 kWh**, atende `controle`, `habitat` e `medico` (**35 kWh** alocados; perda ilustrativa **1,47 kWh**), suspende todas as cargas não essenciais e dispara **`ALERTA CRÍTICO`** para `oxigenio` (15 kWh).
2. **Topologia revela vulnerabilidade concreta (`#2` + `#3`):** `conexoes_criticas()` expõe **4 pontes** na rede nominal, destacando `controle–oxigenio` como ponto único de falha que isola a produção de oxigênio (cujo buffer local de 4,0 kWh cobre apenas 26,7% de um intervalo). Isso fundamenta o critério N-1 como prioridade #1 de expansão.
3. **Eficiência ambiental: menor distância ≠ menor perda (`#4` + `#5` + `#8`):** entre `armazenamento` e `medico`, Dijkstra escolhe **3 km** via `controle` (desviando para **5 km** via `habitat` em falha). No cenário nominal (`80 kWh`), dividir o fluxo nas duas rotas reduz a perda ilustrativa para **7,68 kWh** (vs **8,0 kWh** na divisão 50/50 — economia de **4%**, mesma proporção de **12,0 vs 12,5 kWh** no exemplo `D = 100 kWh` de `#5`); já na falha de `controle–medico`, concentrar tudo na rota B eleva a perda para **19,2 kWh** (eficiência cai de **90,4%** para **76,0%**).
4. **Governança auditável com humano no comando:** o SIGIC recomenda e alerta, mas decisões críticas — como o déficit em `40 kWh` que deixa `oxigenio` descoberto, o isolamento de P1 ou a manutenção em `controle` — exigem intervenção do Operador, revisão periódica pelo Comitê Técnico-Social e registro auditável do motivo.

### 6.2 Reprodução das Evidências Conferidas

Todas as saídas de topologia, criticidade, rotas, perdas e cenários citadas neste documento foram verificadas em Python 3.11 (biblioteca padrão apenas) diretamente contra a execução real do SIGIC integrado e os commits listados em *Fontes Técnicas Conferidas*:

- **Topologia e essenciais (`#2`, `71edcd4`):** `MODULOS` soma 80,0 kWh (P1 = 50,0 kWh; P2 = 8,0 kWh; P3 = 12,0 kWh; P4 = 10,0 kWh) e 172,0 kWh de armazenamento (150,0 kWh central + 22,0 kWh locais).
- **Criticidade (`#3`, `c680ae0` sobre `#2`, `71edcd4`):** `conexoes_criticas(construir_grafo(), 'armazenamento')` retorna `[('agricultura', 'habitat', ['agricultura', 'laboratorio']), ('agricultura', 'laboratorio', ['laboratorio']), ('comunicacao', 'controle', ['comunicacao']), ('controle', 'oxigenio', ['oxigenio'])]`.
- **Rota mínima e reroteamento (`#4`, `91f1f4a` sobre `#2`, `71edcd4`):** `dijkstra(g, 'armazenamento', 'medico')` retorna `(['armazenamento', 'controle', 'medico'], 3.0)` no nominal e `(['armazenamento', 'habitat', 'medico'], 5.0)` sem `controle–medico` (ou sem `controle`).
- **Otimização de perdas (`#5`, `68683e9`):** `otimizar_perdas(100, 0.002, 0.003)` retorna `x_a_kwh ≈ 60.0`, `x_b_kwh ≈ 40.0`, `perda_kwh = 12.0`, `perda_referencia_kwh = 12.5`.
- **Simulação de cenários (`#8`, `d6301eb` — reproduzido via `python3 codigo_fonte.py` opção `5` e `simular(g, MODULOS, ...)`):**
  - `simular(g, MODULOS, 'nominal')`: `energia_disponivel_kwh = 150.0`, `demanda_kwh = 80.0`, `rota_medico = (['armazenamento', 'controle', 'medico'], 3.0)`, `perdas_kwh = 7.68`, `perda_referencia_kwh = 8.0`, `eficiencia_otimizada_pct = 90.4`, 8/8 atendidos, `alertas = []`.
  - `simular(g, MODULOS, 'falha')`: `rota_medico = (['armazenamento', 'habitat', 'medico'], 5.0)`, `perdas_kwh = 19.2`, `eficiencia_otimizada_pct = 76.0`, 8/8 atendidos, 2 alertas.
  - `simular(g, MODULOS, 'escassez')` (`40,0 kWh`): `rota_medico = (['armazenamento', 'controle', 'medico'], 3.0)`, `modulos_atendidos = ['controle', 'habitat', 'medico']` (35,0 kWh), `modulos_impactados = ['oxigenio', 'armazenamento', 'comunicacao', 'agricultura', 'laboratorio']`, `perdas_kwh = 1.47`, `perda_referencia_kwh = 1.53125`, `eficiencia_otimizada_pct = 95.8`, 3 alertas (incluindo `ALERTA CRÍTICO` para `oxigenio`).
  - `simular(g, MODULOS, {'id': 'escassez', 'energia_disponivel_kwh': 60.0})`: `modulos_atendidos = ['controle', 'habitat', 'medico', 'oxigenio', 'armazenamento', 'comunicacao']` (58,0 kWh), `modulos_impactados = ['agricultura', 'laboratorio']`, `perdas_kwh = 4.0368`, `perda_referencia_kwh = 4.205`, `eficiencia_otimizada_pct = 93.04`, 1 alerta informativo.
  - `simular(g, MODULOS, {'id': 'falha', 'aresta_removida': ('controle', 'oxigenio')})`: `modulos_sem_acesso = ['oxigenio']`, 7/8 atendidos (65,0 kWh), `perdas_kwh = 5.07`, `ALERTA CRÍTICO` de isolamento essencial.
  - `simular(g, MODULOS, {'id': 'falha', 'modulo_manutencao': 'controle'})`: `rota_medico = (['armazenamento', 'habitat', 'medico'], 5.0)`, `modulos_sem_acesso = ['comunicacao', 'controle', 'oxigenio']`, 5/8 atendidos (51,0 kWh), `perdas_kwh = 7.803`, alertas críticos para `controle` e `oxigenio`.

---

*Seção sincronizada com a execução real do SIGIC integrado (`#8`, PR `#28` / `d6301eb`) e pronta para incorporação em `documentacao_complementar.pdf` (`#10`) e para o roteiro do vídeo (`#9` / `#11`).*
