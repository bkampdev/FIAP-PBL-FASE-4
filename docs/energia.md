# Modelo didático de perdas de energia

Para um intervalo simulado, distribuímos uma energia total D, em kWh, entre duas rotas independentes: x pela rota A e D − x pela rota B. O modelo sintético de perda é

**L(x) = a·x² + b·(D − x)²**, em kWh.

Os coeficientes a e b são não negativos e medidos em 1/kWh; D e as capacidades por rota são não negativos e finitos, em kWh no mesmo intervalo. D representa energia distribuída na entrada das rotas, não uma garantia de energia líquida entregue ao destino. A energia líquida ilustrativa é D − L; o modelo não impõe que L ≤ D e deve ser usado apenas em faixas em que essa interpretação seja fisicamente coerente. Os coeficientes são hipotéticos, não medições nem derivados da distância. Supõe-se que ambas as rotas estejam disponíveis, sejam independentes, sem trechos compartilhados e que suas perdas sejam aditivas; não se modelam tensão, correntes, conversão ou perdas em trechos comuns.

## Domínio e cálculo

Com capacidades C_A e C_B, o domínio é **max(0, D − C_B) ≤ x ≤ min(D, C_A)**; uma capacidade omitida não restringe a rota além de D. Se o limite inferior ultrapassa o superior, a demanda é inviável. Dentro do domínio:

- L'(x) = 2ax − 2b(D − x), e L''(x) = 2(a + b) ≥ 0.
- Para a + b > 0, o ponto estacionário é x* = bD/(a + b). A função compara sua perda, quando viável, com as perdas dos dois extremos; a convexidade garante o mínimo global.
- Se a = b = 0, toda divisão viável tem perda zero; adotamos a própria divisão de referência.
- A referência começa em D/2 para cada rota e limita x ao intervalo viável. Assim, referência e mínimo usam a mesma D e respeitam as mesmas capacidades. Os valores são floats; entradas inválidas e capacidades insuficientes geram erros explícitos.

## Conta manual e consequência para a Aurora Siger

A topologia sintética informada para a rede nominal dispõe destas rotas de `armazenamento` a `medico`:

- A: `armazenamento → controle → medico`, 1 + 2 = **3 km**.
- B: `armazenamento → habitat → medico`, 2 + 3 = **5 km**.

Os trechos são distintos, apesar de compartilharem origem e destino. Supondo capacidade de pelo menos 100 kWh em cada rota, D = 100 kWh, a = 0,002/kWh e b = 0,003/kWh, temos x* = 0,003 × 100 / 0,005 = **60 kWh** em A e **40 kWh** em B. A perda otimizada é 0,002 × 60² + 0,003 × 40² = **12 kWh**. Na referência de 50/50, a perda é 0,002 × 50² + 0,003 × 50² = **12,5 kWh**. A diferença é **0,5 kWh por intervalo**, ou **4% da perda de referência**; a energia líquida ilustrativa passa de 87,5 para 88 kWh.

A derivada é −0,6 em x = 0 e 0,4 em x = 100. Os extremos têm perdas de 30 e 20 kWh, respectivamente, maiores que os 12 kWh em x = 60. Isso exemplifica uma decisão de distribuição capaz de reduzir perdas para a mesma energia de entrada, sob as hipóteses do modelo; não comprova economia real da colônia.

**Menor distância e menor perda são problemas distintos.** Dijkstra compara quilômetros e identifica A como caminho mais curto neste exemplo; a minimização energética compara perdas em kWh e escolhe uma divisão entre as duas rotas disponíveis. Distância, sozinha, não determina os coeficientes ou a divisão ótima. Em falha ou manutenção que indisponibilize uma rota, a hipótese de duas rotas disponíveis deixa de valer e o cenário precisa usar capacidades coerentes com a rede alterada.

## Reprodução

Na raiz do repositório, com Python 3.11 e biblioteca padrão:

```sh
python3 -c "from arquivos_auxiliares.energia import otimizar_perdas; print(otimizar_perdas(100, 0.002, 0.003))"
python3 -m unittest discover -s tests -v
```

Resultado observado: `{'x_a_kwh': 60.00000000000001, 'x_b_kwh': 39.99999999999999, 'perda_kwh': 12.0, 'perda_referencia_kwh': 12.5}`. As diferenças em x decorrem da representação em ponto flutuante. A topologia deve ser conferida na integração com a base nominal antes de fechar o PDF ou gravar o vídeo.
