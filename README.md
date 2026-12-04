# SIGIC — Aurora Siger

Projeto didático do Grupo 34 para representar a distribuição de energia da colônia. Os valores são sintéticos. O grafo usa distância em km; a simulação usa energia em kWh por intervalo. A rota mais curta não é necessariamente a solução de menor perda energética.

## Estado deste draft

O menu depende de `dados`, `exploracao`, `rotas` e `cenarios` em `arquivos_auxiliares/`. Até integrar as frentes, `python3 codigo_fonte.py` informa a ausência dos módulos e não executa o sistema. Os testes do menu usam fixtures e não demonstram os cálculos reais. Veja [contratos](docs/contratos.md).

Com os módulos integrados, execute com Python 3.11 e biblioteca padrão:

```sh
python3 codigo_fonte.py
python3 -m unittest discover -s tests -v
```

Escolha `1` para rede e matriz, `2` para metadados, `3` para buscas e conexões críticas, `4` para Dijkstra e `5` para cenário. Os IDs aparecem na rede; `0` volta nos campos de módulo e sai no menu principal. Em cenários, use `nominal`, `falha` ou `escassez`.

Exemplo observado **nos testes com fixtures**, não na rede final:

```text
Opção: x
Opção inválida. Escolha uma opção do menu.
```

Também foi testada uma composição temporária dos heads de dados `3cd5064`, exploração `90f5548` e rotas `779f130`, com substituto temporário que impede simular. Nela, a consulta de `medico` mostrou `Suporte médico` e prioridade `1`; a opção 4 retornou:

```text
Rota: armazenamento -> controle -> medico | distância: 3 km
```

A opção 3 mostrou `controle — oxigenio: oxigenio (essencial)`. Essa verificação parcial não inclui a implementação real de cenários nem confirma a entrega integrada.
