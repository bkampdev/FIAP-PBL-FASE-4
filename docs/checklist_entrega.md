# Checklist e Procedimento de Entrega — Grupo 34 (Aurora Siger / SIGIC)

Referência: **Issue #10 — Validar o ZIP e registrar a entrega no FIAP ON**  
Responsável: **Guilherme (`bkampdev`)** · Revisão sugerida: **Lorenzo (`Rocha0306`)**  
Prazo oficial do portal: **04/12/2026 às 23h59 (horário de Brasília)** — reservar margem para upload e conferência do comprovante.

---

## 1. Estrutura obrigatória do pacote ZIP

O script [`scripts/montar_entrega.py`](../scripts/montar_entrega.py) gera o pacote localmente em `entregaveis/FIAP_PBL_Fase4_Grupo34_Aurora_Siger.zip` com a seguinte estrutura exata **na raiz do ZIP** (sem pasta intermediária envolvendo a raiz):

```text
FIAP_PBL_Fase4_Grupo34_Aurora_Siger.zip
├── codigo_fonte.py                    # Obrigatório (#1) — ponto de entrada executável (Python 3.11 stdlib)
├── rede_colonia.pdf                   # Obrigatório (#6) — mapa ponderado da colônia preservado byte-a-byte
├── link_video.txt                     # Obrigatório (#9/#11) — gerado de arquivo privado local com URL real
├── documentacao_complementar.pdf      # Opcional (#5, #7, #10) — incluído automaticamente se existir na raiz
└── arquivos_auxiliares/               # Obrigatório (#1–#5, #8) — pacote Python e recursos auxiliares do SIGIC
    ├── __init__.py
    └── ...                            # Sem __pycache__, *.pyc, .DS_Store ou arquivos de vídeo
```

### Regras de segurança e privacidade
- **Nunca** inserir URL fictícia ou placeholder em `link_video.txt`.
- **Nunca** versionar ou enviar ao GitHub público:
  - o arquivo privado com o link não listado do YouTube;
  - o diretório `entregaveis/` ou o ZIP final contendo `link_video.txt`;
  - gravações brutas de câmera ou arquivos `.mp4` renderizados.
- O arquivo `.mp4` renderizado (#11) fica **fora do ZIP** (opcionalmente validado e copiado ao lado do ZIP em `entregaveis/`) para não inflar o upload no FIAP ON.
- O manifesto local (`entregaveis/manifesto_entrega.json`) mascara a URL do vídeo (mantendo apenas esquema, domínio e prefixo SHA-256) para evitar vazamento acidental ao registrar evidências no PR.

---

## 2. Dependências da entrega e integração entre issues

| Artefato | Obrigatório | Issues de origem | Critério verificado pelo empacotador |
| --- | --- | --- | --- |
| `codigo_fonte.py` | Sim | #1 | Sintaxe Python 3.11 válida, zero imports externos fora da stdlib/`arquivos_auxiliares`, executa com `python3 codigo_fonte.py` a partir do ZIP extraído |
| `arquivos_auxiliares/` | Sim | #1, #2, #3, #4, #5, #8 | Contém módulos `.py` válidos (stdlib apenas), exclui `__pycache__`/`*.pyc`, rejeita arquivos de vídeo |
| `rede_colonia.pdf` | Sim | #6 | Assinatura `%PDF-`, marcador `%%EOF`, tamanho > 0, preservação byte-a-byte verificada via SHA-256 pós-extração |
| Arquivo privado com URL real | Sim | #9, #11 | Fora do rastreamento do Git, HTTPS válido do YouTube (não listado), bloqueia placeholders/URLs fictícias |
| `documentacao_complementar.pdf` | Opcional (recomendado) | #5, #7, #2, #10 | Consolida modelagem energética (#5), justificativa das estruturas (#2) e análise ESG/governança (#7); validado como PDF íntegro e preservado byte-a-byte |
| Vídeo `.mp4` final | Opcional (fora do ZIP) | #11 | Validado (`ftyp` ISO BMFF) e mantido em `entregaveis/` **fora do ZIP** |

> **Nota sobre `documentacao_complementar.pdf`**: o PDF complementar será gerado/consolidado assim que os textos definitivos de modelagem matemática (#5 — Eduardo) e sustentabilidade/governança (#7 — Lorenzo), alinhados aos dados de #2 (Davi), estiverem fechados e integrados à mesma versão do código.

---

## 3. Como usar o empacotador (`scripts/montar_entrega.py`)

Todos os comandos abaixo usam apenas **Python 3.11+ e biblioteca padrão**.

### 3.1. Diagnóstico prévio das dependências

Antes de gerar o ZIP, verifique quais arquivos obrigatórios já estão presentes na worktree integrada:

```bash
python3 scripts/montar_entrega.py --verificar-dependencias
```

Saída em JSON (útil para automação e conferência):

```bash
python3 scripts/montar_entrega.py --verificar-dependencias --json
```

### 3.2. Preparar o arquivo privado com a URL real (fora do Git)

Após publicar o vídeo de até 5 minutos no YouTube como **Não listado** (#9), salve a URL em um arquivo **fora do repositório Git** (por exemplo, `~/.sigic_privado/link_video.txt` ou `/tmp/link_video_privado.txt`), contendo apenas uma linha com o link real (`https://youtu.be/...` ou `https://www.youtube.com/watch?v=...`).

O empacotador **recusa automaticamente** o arquivo de link caso ele esteja rastreado pelo Git.

### 3.3. Gerar e validar o ZIP em `entregaveis/`

Comando completo percorrendo todas as opções do menu SIGIC (#1) a partir do ZIP extraído (visualização da rede, consulta de módulo, BFS/DFS/críticas, Dijkstra `armazenamento` → `medico`, simulações `nominal`, `falha` e `escassez`, e saída limpa `0`):

```bash
python3 scripts/montar_entrega.py \
  --link-video /caminho/privado/link_video.txt \
  --entradas-teste "1\n2\nmedico\n3\narmazenamento\n4\narmazenamento\nmedico\n5\nnominal\n5\nfalha\n5\nescassez\n0\n" \
  --verificar-url
```

Com vídeo MP4 validado (mantido **fora do ZIP** em `entregaveis/`), exigindo `documentacao_complementar.pdf` e usando um arquivo de roteiro de entradas (`--arquivo-entradas-teste`):

```bash
python3 scripts/montar_entrega.py \
  --link-video /caminho/privado/link_video.txt \
  --video-mp4 /caminho/privado/apresentacao_sigic.mp4 \
  --exigir-doc-complementar \
  --arquivo-entradas-teste /caminho/local/roteiro_menu.txt \
  --verificar-url
```

### 3.4. O que o script valida automaticamente após gerar o ZIP

1. **Integridade do ZIP**: `ZipFile.testzip()`, ausência de caminhos inseguros (`..` ou absolutos) e ausência de arquivos `.mp4`/vídeo dentro do ZIP.
2. **Nomes exatos na raiz**: `codigo_fonte.py`, `rede_colonia.pdf`, `link_video.txt`, `arquivos_auxiliares/` (e `documentacao_complementar.pdf` quando incluído).
3. **Preservação dos PDFs**: extração em diretório temporário limpo e comparação de SHA-256 entre os PDFs originais e os PDFs extraídos do ZIP.
4. **Execução em pasta limpa sem dependências externas**: executa `python3 -E -s codigo_fonte.py` com `PYTHONNOUSERSITE=1` dentro da pasta extraída e exige código de saída `0`.
5. **Registro do pacote**: grava `entregaveis/manifesto_entrega.json` com commit Git (`HEAD`), branch, tamanho/SHA-256 do ZIP, hashes dos PDFs e resultado da execução.

---

## 4. Checklist de conferência antes do upload (Rubrica — 10,0 pontos)

### Conferência técnica da extração limpa
- [ ] Extrair `entregaveis/FIAP_PBL_Fase4_Grupo34_Aurora_Siger.zip` em uma pasta vazia e executar manualmente `python3 codigo_fonte.py` sem instalar bibliotecas externas.
- [ ] Percorrer no menu:
  - [ ] Visualização da rede (8 módulos: `habitat`, `controle`, `armazenamento`, `agricultura`, `laboratorio`, `comunicacao`, `medico`, `oxigenio`, arestas em km).
  - [ ] Consulta detalhada de módulo (consumo, prioridade, capacidade, status) e tratamento de módulo inválido.
  - [ ] Exploração BFS/DFS e detecção de conexões críticas.
  - [ ] Caminho mínimo por Dijkstra (`armazenamento` → `medico`) e recálculo em falha/indisponibilidade.
  - [ ] Simulações: nominal, falha/manutenção e escassez de energia (kWh, prioridades, alertas essenciais, comparação referência vs. otimizado sem alterar a rede nominal).
- [ ] Abrir `rede_colonia.pdf` extraído e conferir legibilidade, vértices, arestas, pesos em km, legenda e coerência com o código.
- [ ] Se incluído, abrir `documentacao_complementar.pdf` extraído e conferir legibilidade, fórmulas (#5), justificativa das estruturas (#2) e análise ESG/governança (#7).
- [ ] Abrir a URL de `link_video.txt` em **janela anônima (sem login)**: confirmar vídeo **Não listado**, áudio claro, tela legível e duração **≤ 5:00**.

### Conferência da rubrica oficial (10,0 pontos)
- [ ] **Integração (2,0 pts)**: menu unificado em `codigo_fonte.py`, contratos consistentes entre dados, grafo, algoritmos, simulações, PDF e vídeo.
- [ ] **Organização (2,0 pts)**: nomes exatos dos arquivos no ZIP, código legível/comentado, execução direta sem dependências externas e documentação clara.
- [ ] **Algoritmos (2,5 pts)**: BFS, DFS, detecção de conexões críticas, Dijkstra ponderado não negativo e modelagem/otimização matemática com derivada.
- [ ] **Estruturas de dados (1,5 pts)**: listas, tuplas, dicionários, lista e matriz de adjacência derivadas da mesma base, com justificativa documentada.
- [ ] **Sustentabilidade e governança (2,0 pts)**: gestão energética/smart grid, prioridades críticas (oxigênio, suporte médico, habitat/controle), revisão/governança e distinção entre resultados simulados e propostas futuras.

### Registro do commit e envio no FIAP ON (etapa manual)
- [ ] Registrar no manifesto local (`entregaveis/manifesto_entrega.json`) o hash do commit final integrado usado para gerar o ZIP.
- [ ] Acessar o portal **FIAP ON** com a conta do **Grupo 34** e enviar **somente o ZIP** gerado em `entregaveis/` (não anexar MP4 pesado no ZIP).
- [ ] Conferir na tela do FIAP ON o nome do arquivo anexado, o tamanho e o status de envio confirmado.
- [ ] Salvar o comprovante (print/protocolo) no canal privado do Grupo 34 (nunca no repositório público).
