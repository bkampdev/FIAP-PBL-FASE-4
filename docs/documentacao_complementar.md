# Aurora Siger — Documentação Técnica Complementar (SIGIC)

**Sistema:** Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia (SIGIC)  
**Projeto:** FIAP PBL Fase 4 · Grupo 34  
**Base de código conferida:** `main` (`df353507f1d80d2f6e574f73f5fda78a814f883b`) · ESG sincronizado com `docs/esg.md` (`6748eebd`)  
**Gerador PDF:** [`scripts/gerar_documentacao_complementar.py`](../scripts/gerar_documentacao_complementar.py) (Python 3.11+, biblioteca padrão)  
**Mapa separado:** `rede_colonia.pdf` (entregue na raiz do ZIP)

> **Aviso de escopo didático:** Todos os parâmetros de consumo (`kWh/intervalo`), capacidades (`kWh`), distâncias (`km`) e coeficientes de perda (`1/kWh`) são **dados sintéticos e didáticos**, sem medições físicas reais. Este documento não contém dados pessoais nem URL de vídeo.

---

## 1. Estruturas de Dados, Contratos e Separação de Indicadores

- **`MODULOS` (`dict` por ID fixo):** consulta direta por identificador (`habitat`, `controle`, `armazenamento`, `agricultura`, `laboratorio`, `comunicacao`, `medico`, `oxigenio`), armazenando `nome`, `consumo_kwh`, `prioridade` (menor número = atendido primeiro), `capacidade_kwh`, `comunicacao`, `status` e `essencial`.
- **`ARESTAS` (`list` de tuplas):** 8 ligações não dirigidas `(origem, destino, distancia_km)` com pesos finitos e não negativos somando **14,0 km**.
- **`construir_grafo()` e `matriz_adjacencia()`:** derivam, sem mutar as entradas, a lista de adjacência simétrica (`dict[str, dict[str, float]]`) e a matriz `8 × 8` em ordem alfabética (`0` na diagonal, `None` para ausência de ligação).
- **Menor distância (`km`) ≠ menor perda energética (`kWh`):** `dijkstra()` minimiza a soma de distâncias em `km` (`armazenamento -> controle -> medico`, **3,0 km**; alternativa via `habitat`, **5,0 km**); `otimizar_perdas()` minimiza perdas quadráticas em `kWh` entre rotas independentes; `bfs()`/`dfs()` e `conexoes_criticas()` avaliam alcançabilidade em cópia isolada sem usar pesos.

---

## 2. Inventário Nominal e Evidência Real de Conectividade

| ID (fixo) | Módulo | Consumo (kWh/int.) | Capacidade (kWh) | Prioridade | Essencial | Grau | Papel operacional |
| --- | --- | ---: | ---: | :---: | :---: | :---: | --- |
| `controle` | Controle | 8,0 | 3,0 | P1 | Sim | 4 | Telemetria, proteção e vértice de articulação (`oxigenio`, `comunicacao`) |
| `habitat` | Habitação | 18,0 | 5,0 | P1 | Sim | 3 | Abrigo coletivo, pressurização e controle térmico |
| `medico` | Suporte médico | 9,0 | 4,0 | P1 | Sim | 2 | Equipamentos vitais e emergências clínicas |
| `oxigenio` | Produção de oxigênio | 15,0 | 4,0 | P1 | Sim | 1 | Atmosfera respirável; depende da ponte `controle-oxigenio` |
| `armazenamento` | Armazenamento de energia | 2,0 | 150,0 | P2 | Não | 2 | Banco central de baterias e despacho para o anel |
| `comunicacao` | Comunicação | 6,0 | 2,0 | P2 | Não | 1 | Coordenação de incidentes; depende de `comunicacao-controle` |
| `agricultura` | Agricultura | 12,0 | 2,0 | P3 | Não | 2 | Segurança alimentar; ponte intermediária para `laboratorio` |
| `laboratorio` | Laboratório | 10,0 | 2,0 | P4 | Não | 1 | Pesquisa científica; primeira carga adiável em déficit |
| **Total (8)** | **4 essenciais (P1 = 50,0 kWh)** | **80,0** | **172,0** | **P1–P4** | **4 / 8** | **16** | **Todos ativos (`comunicacao=True`); 150 central + 22 locais** |

- **BFS (`armazenamento`):** `armazenamento -> controle -> habitat -> comunicacao -> medico -> oxigenio -> agricultura -> laboratorio`
- **DFS (`armazenamento`):** `armazenamento -> controle -> comunicacao -> medico -> habitat -> agricultura -> laboratorio -> oxigenio`
- **4 conexões críticas (`conexoes_criticas`):** `controle-oxigenio` (2,0 km, isola `oxigenio` **[ESSENCIAL]**), `comunicacao-controle` (1,0 km, isola `comunicacao`), `agricultura-habitat` (2,0 km, isola `agricultura` e `laboratorio`), `agricultura-laboratorio` (1,0 km, isola `laboratorio`).
- **Anel redundante:** `armazenamento-controle-medico-habitat` (8,0 km), garantindo duas rotas disjuntas entre `armazenamento` e `medico`.

---

## 3. Modelagem Matemática de Perdas Energéticas (`arquivos_auxiliares/energia.py`)

Para uma energia total $D$ (em `kWh` por intervalo) distribuída em $x$ pela Rota A (`armazenamento -> controle -> medico`, 3 km) e $D - x$ pela Rota B (`armazenamento -> habitat -> medico`, 5 km):

- **Função de perda:** $L(x) = a x^2 + b (D - x)^2$, com coeficientes hipotéticos $a = 0{,}002\text{ /kWh}$ e $b = 0{,}003\text{ /kWh}$.
- **Domínio viável com capacidades:** $\max(0, D - C_B) \le x \le \min(D, C_A)$ (lança `ValueError` se o limite inferior exceder o superior).
- **1ª derivada:** $L'(x) = 2ax - 2b(D - x) = 2(a + b)x - 2bD = 0 \implies x^* = \frac{bD}{a + b}$.
  - Para $a = 0{,}002$ e $b = 0{,}003$: $x^* = 0{,}60 D$ na Rota A e $0{,}40 D$ na Rota B.
- **2ª derivada:** $L''(x) = 2(a + b) = 0{,}010 > 0$ — função estritamente convexa, garantindo mínimo global único (comparado aos extremos viáveis quando há gargalo de capacidade; se $a = b = 0$, adota-se a referência $D/2$).
- **Economia relativa sobre a referência 50/50 sem gargalo:** $\frac{L(D/2) - L(x^*)}{L(D/2)} = \frac{(a - b)^2}{(a + b)^2} = \frac{0{,}001^2}{0{,}005^2} = 4{,}0\%$.

### Verificação Numérica (Integrado vs. Exemplo Didático #5 vs. Extrapolação)

| Caso analisado | $D$ (kWh) | $C_A / C_B$ | $x_A / x_B$ (kWh) | $L_{\text{ref}}$ (kWh) | $L_{\text{ót}}$ (kWh) | Economia | Observação |
| --- | ---: | :---: | :---: | ---: | ---: | ---: | --- |
| Integrado Nominal | 80,0 | 80 / 80 | 48,0 / 32,0 | 8,00 | **7,68** | 0,32 (4%) | Execução real (menu opção 5) |
| Integrado Falha (A fora) | 80,0 | 0 / 80 | 0,0 / 80,0 | 19,20 | **19,20** | 0,00 (0%) | Concentração na Rota B (+150% perda) |
| Integrado Escassez (40 kWh) | 35,0 | 35 / 35 | 21,0 / 14,0 | 1,53125 | **1,47** | 0,06125 (4%) | Sobre os 35 kWh alocados (P1) |
| Exemplo didático #5 | 100,0 | 100 / 100 | 60,0 / 40,0 | 12,50 | **12,00** | 0,50 (4%) | Exemplo unitário separado dos 80 kWh |
| Gargalo de capacidade | 100,0 | 40 / 100 | 40,0 / 60,0 | 14,00 | **14,00** | 0,00 (0%) | $x^* = 60$ inviável; ótimo no extremo $x = 40$ |
| Extrapolação ($L > D$) | 1.000,0 | 1000 / 1000 | 600,0 / 400,0 | 1.250,00 | **1.200,00** | 50,00 (4%) | Confirma que $L > D$ pode ocorrer fora da faixa física |

**Ressalvas metodológicas:** (1) `a` e `b` são hipotéticos (`1/kWh`), não derivados de `km`; (2) no simulador (`cenarios.py`), `otimizar_perdas()` avalia perdas sobre a energia já alocada (`D_aloc`), sem descontar perdas do saldo de priorização; (3) energia líquida ($D - L$) e eficiência ($(D-L)/D$) são ilustrativas e só têm leitura física para $L \le D$; (4) o modelo assume duas rotas disjuntas sem trechos compartilhados.

---

## 4. Casos Integrados Reais (`python3 codigo_fonte.py`, opção 5)

| Cenário | Disp. (kWh) | Dem. (kWh) | Aloc. (kWh) | Rota médica (km) | A / B (kWh) | Perda ref. -> ót. (kWh) | Eficiência ilust. | Atendidos / Impactados |
| --- | ---: | ---: | ---: | --- | :---: | :---: | :---: | :---: |
| **Nominal** | 150,0 | 80,0 | 80,0 | `armazenamento -> controle -> medico` (3,0 km) | 48,0 / 32,0 | 8,00 -> **7,68** (-0,32) | 90,0% -> **90,4%** | 8 / 0 (0 alertas) |
| **Falha (`controle-medico`)** | 150,0 | 80,0 | 80,0 | `armazenamento -> habitat -> medico` (5,0 km) | 0,0 / 80,0 | 19,20 -> **19,20** (0,00) | 76,0% -> **76,0%** | 8 / 0 (2 alertas) |
| **Escassez (40 kWh)** | 40,0 | 80,0 | 35,0 | `armazenamento -> controle -> medico` (3,0 km) | 21,0 / 14,0 | 1,53125 -> **1,47** (-0,06125) | 95,625% -> **95,8%** | 3 / 5 (3 alertas) |

- **Nominal:** todos os 8 módulos atendidos; `L(48) = 0,002×48² + 0,003×32² = 4,608 + 3,072 = 7,68 kWh` vs. `L(40) = 8,00 kWh`.
- **Falha (`controle-medico`):** removida apenas na cópia do grafo; 8/8 módulos acessíveis; desvio de 5,0 km pela Rota B concentra 80 kWh com perda de `19,20 kWh` (`+150%` sobre o nominal) e emite 2 alertas.
- **Escassez (40 kWh):** aloca `controle` (8) + `habitat` (18) + `medico` (9) = **35,0 kWh**; sobram **5,0 kWh** (< 15,0 kWh indivisíveis de `oxigenio`), disparando **ALERTA CRÍTICO** energético para `oxigenio` e suspendendo as 4 cargas não essenciais (`armazenamento`, `comunicacao`, `agricultura`, `laboratorio`).
- **Distinção entre escassez e isolamento topológico:** na escassez, `oxigenio` permanece conectado (`modulos_sem_acesso = []`). O isolamento topológico ocorre na ruptura da ponte `controle-oxigenio` (opção 3 / `conexoes_criticas`, ou `aresta_removida=('controle', 'oxigenio')`: `modulos_sem_acesso = ['oxigenio']`, `D_aloc = 65 kWh`, perda `5,07 kWh`) ou em manutenção de `controle` (`modulos_sem_acesso = ['comunicacao', 'controle', 'oxigenio']`, `medico` via Rota B 5 km, `D_aloc = 51 kWh`, perda `7,803 kWh`).

---

## 5. Sustentabilidade (E), Prioridade Social (S) e Governança (G)

### Pilar Social (S)
- **Faixas acumuladas:** P1 essenciais = **50,0 kWh (62,5%)**; P1+P2 = **58,0 kWh (72,5%)**; P1..P3 = **70,0 kWh (87,5%)**; P1..P4 = **80,0 kWh (100%)**.
- **Escassez moderada (60 kWh) vs. severa (40 kWh):** com `60,0 kWh` disponíveis, `simular()` atende integralmente P1+P2 (`58,0 kWh`, 6 módulos), impacta apenas `agricultura` e `laboratorio` (`22,0 kWh`), estima perda de `4,0368` vs. `4,205 kWh` (`93,04%` vs. `92,75%`) e não dispara alerta crítico. Abaixo de `50,0 kWh` (`40,0 kWh`), o desempate alfabético em P1 serve apenas para diagnóstico e alerta; racionamento entre P1 exige decisão humana imediata.
- **Autonomia local (`capacidade_kwh / consumo_kwh`):** `oxigenio` 4/15 (`26,7%`), `habitat` 5/18 (`27,8%`), `controle` 3/8 (`37,5%`), `medico` 4/9 (`44,4%`). Buffers garantem transição, não substituem redundância física.

### Pilar Ambiental (E)
- **Redução de perdas:** balanceamento convexo evita o salto para `12,80 kWh` (100% Rota A) ou `19,20 kWh` (100% Rota B); corte escalonado desliga primeiro `laboratorio` (P4) e `agricultura` (P3).
- **Armazenamento (172 kWh = 150 central + 22 locais):** políticas propostas (fora do código atual) incluem piso protegido de `50,0 kWh` (`33,3%`) para 1 intervalo pleno de P1, preservação dos `16,0 kWh` locais de P1 para falhas súbitas e controle de descargas profundas.
- **Critérios objetivos de expansão N-1:** (1) redundância obrigatória para P1 — prioridade #1 em `oxigenio` (ponte `controle-oxigenio`, 15 kWh); (2) 2º caminho para telemetria em `comunicacao` (P2, 6 kWh); (3) duplo ganho confiabilidade + divisão de perdas; (4) proporcionalidade socioambiental adiando obras físicas em P3/P4.

### Pilar de Governança (G)
- **Papéis institucionais (sem dados pessoais):** Operador de Sala de Controle (Smart Grid), Comitê Técnico-Social de Prioridades, Auditor de Governança e Segurança, e Equipe de Manutenção e Campo.
- **Revisão de prioridades:** proposta fundamentada em `kWh`/vida -> simulação prévia em cópia -> aprovação colegiada + versionamento Git.
- **Trilha auditável mínima:** `id_evento`, `timestamp_intervalo`, `versao_sistema`, `papel_responsavel`, `cenario_e_indicadores`, `recomendacao_sigic` vs. `decisao_executada`, `motivo_decisao` e `modulos_impactados`.
- **5 gatilhos obrigatórios *Human-in-the-Loop*:** (1) déficit essencial `< 50 kWh`; (2) isolamento de módulo P1; (3) desempate interno em P1; (4) manutenção em vértice de articulação/ponte crítica; (5) conflito entre menor distância (`km`) e menor perda (`kWh`) ou capacidade.

---

## 6. Separação Simulado vs. Proposto e Reprodutibilidade

- **Implementado no código atual (`main df353507f1d8`):** malha 8×8 com 4 pontes, BFS/DFS/Dijkstra, otimização convexa em duas rotas independentes, simulação em cópia (`nominal`/`falha`/`escassez`), CLI Python 3.11 stdlib e mapa vetorial `rede_colonia.pdf`.
- **Melhorias futuras propostas (fora do código):** ligação física N-1 para `oxigenio` e `comunicacao`, fluxo multiponto calibrado em campo, piso automático de reserva no banco de baterias, telemetria SCADA e log de auditoria imutável assinado.
- **Reprodução:** na raiz extraída do ZIP, execute `python3 codigo_fonte.py` (opções 1 a 5); no repositório de código, execute `python3 -m unittest discover -s tests -v`.
