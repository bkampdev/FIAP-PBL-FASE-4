# Mapa Ponderado da Colônia Aurora Siger (`rede_colonia.pdf`)

Documentação de apoio da Issue #6 (`Produzir o mapa ponderado da colônia em PDF`) para o SIGIC — FIAP PBL Fase 4 (Grupo 34).

## Fonte única de dados (sem duplicação)

O gerador [`scripts/gerar_mapa.py`](../scripts/gerar_mapa.py) não replica `MODULOS` nem `ARESTAS`. Ele consome diretamente `arquivos_auxiliares/dados.py` publicado no PR #21 de Davi para a Issue #2 (branch `fase4/daviconinck/02-dados`, commit `71edcd4b49b215dcb8c8aa5040f4fa31891faa65`, já integrado em `main`).

- **Execução após integração de #2 em `main`:**
  ```bash
  python3 scripts/gerar_mapa.py
  python3 scripts/gerar_mapa.py --verificar rede_colonia.pdf
  ```
- **Execução antes da integração de #2 (referenciando diretamente o commit publicado):**
  ```bash
  python3 scripts/gerar_mapa.py --git-ref 71edcd4b49b215dcb8c8aa5040f4fa31891faa65 --saida rede_colonia.pdf
  python3 scripts/gerar_mapa.py --git-ref 71edcd4b49b215dcb8c8aa5040f4fa31891faa65 --verificar rede_colonia.pdf
  ```
- **Dependências:** apenas biblioteca padrão do Python 3.11 (`zlib`, `importlib`, `argparse`, `heapq`, `collections`). O PDF vetorial é gerado de forma determinística (reproduzível byte a byte).

## Desenho da rede e rotas alternativas

A malha nominal da Aurora Siger é um **grafo não dirigido** (conexões bidirecionais, representadas **sem setas**) com peso único e não negativo igual à **distância em quilômetros (km)**. Os valores de consumo e capacidade são didáticos e sintéticos, expressos em **kWh por intervalo simulado** e **kWh**, respectivamente.

- **Núcleo em anel redundante (4 módulos, 4 ligações, 8,0 km):** conecta `armazenamento`, `controle`, `medico` e `habitat`. Esse ciclo assegura contingência física entre o hub de armazenamento (`armazenamento`, 150,0 kWh) e os módulos críticos de suporte à vida.
  - **Rota mínima (principal):** `armazenamento -> controle -> medico` (`1,0 + 2,0 = 3,0 km`).
  - **Rota alternativa (contingência):** `armazenamento -> habitat -> medico` (`2,0 + 3,0 = 5,0 km`), aplicável caso `controle` ou suas arestas entrem em manutenção ou falha (sempre em cópia do cenário, sem alterar a malha nominal).
  - A distância acumulada em km (saída de Dijkstra) e a minimização de perda energética são indicadores distintos.
- **Módulos essenciais (Prioridade 1, 50,0 kWh/intervalo):** `habitat` (18,0 kWh), `oxigenio` (15,0 kWh), `medico` (9,0 kWh) e `controle` (8,0 kWh). Prioridade numérica menor indica atendimento primeiro.
- **Conexões críticas / pontes (4 ligações, 6,0 km):** destacadas em linha tracejada laranja no mapa porque sua remoção desconecta módulos da origem `armazenamento`:
  1. `controle – oxigenio` (`2,0 km`) — isola `oxigenio` (**módulo essencial**).
  2. `controle – comunicacao` (`1,0 km`) — isola `comunicacao`.
  3. `habitat – agricultura` (`2,0 km`) — isola `agricultura` e `laboratorio`.
  4. `agricultura – laboratorio` (`1,0 km`) — isola `laboratorio`.

## Estrutura do PDF (`rede_colonia.pdf`)

1. **Página 1 — Mapa Topológico Ponderado (A4 paisagem):**
   - Cabeçalho com indicadores consolidados (8 módulos, 4 essenciais, 8 ligações / 14,0 km, 80,0 kWh/intervalo de consumo, 172,0 kWh de reserva total).
   - Grafo planar sem cruzamento de arestas, exibindo todos os 8 módulos com ID estável, nome, prioridade, categoria, consumo (kWh), capacidade de armazenamento (kWh), comunicação e status, além dos pesos em `km` sobre cada ligação.
   - Painel lateral com legenda visual, explicação do desenho/rotas alternativas e resumo das 4 conexões críticas.
2. **Página 2 — Inventário Técnico e Auditoria de Correspondência:**
   - Tabela completa dos 8 módulos (`MODULOS`) com totais e grau de cada vértice.
   - Lista numerada das 8 conexões (`ARESTAS`) com peso em `km` e classificação topológica.
   - Matriz de adjacência simétrica (`8 x 8`) em ordem alfabética derivada de `matriz_adjacencia`, destacando diagonal `0`, distâncias em `km` e `—` para `None` (ausência de ligação).

## Correspondência verificada com `arquivos_auxiliares/dados.py`

| Verificação | Base (`71edcd4b49b2`) | `rede_colonia.pdf` |
|---|---|---|
| Vértices (`MODULOS`) | 8 IDs fixos (`habitat`, `controle`, `armazenamento`, `agricultura`, `laboratorio`, `comunicacao`, `medico`, `oxigenio`) | 8/8 presentes na página 1 e na tabela/matriz da página 2 |
| Essenciais (`essencial=True`) | `controle`, `habitat`, `medico`, `oxigenio` (50,0 kWh) | 4/4 destacados em vermelho (P1) |
| Hub de armazenamento | `armazenamento` (150,0 kWh; total 172,0 kWh) | Destacado em âmbar como reserva central |
| Conexões (`ARESTAS`) | 8 arestas não dirigidas, soma `14,0 km` | 8/8 presentes sem setas com pesos exatos em `km` |
| Rotas `armazenamento` -> `medico` | Mínima `3,0 km`; alternativa `5,0 km` | Ambas destacadas no mapa e no texto explicativo |
| Inspeção visual | Renderização via `pdftoppm` das páginas 1 e 2 conferida após revisão visual | Legível, sem sobreposições entre IDs/badges ou cabeçalho/status, sem cortes de texto |

## Histórico de integração e verificação

1. Issue #2 (`PR #21`, commit de dados `71edcd4b49b215dcb8c8aa5040f4fa31891faa65`) integrada em `main`, fornecendo `arquivos_auxiliares/dados.py`.
2. Issue #6 (`PR #29`, commit `0b91cf542b444aea044d050c8c20524c6642b5c3`) integrada em `main`, seguida da revisão visual da Página 1 (alargamento dos cartões para `132 pt`, ajuste tipográfico de ID/badge e título de `armazenamento`, além do texto `"isola módulos"` na legenda).
3. Em qualquer atualização dos dados, confirmar correspondência direta na branch integrada com `python3 scripts/gerar_mapa.py --verificar rede_colonia.pdf`.
