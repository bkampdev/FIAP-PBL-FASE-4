# Cenários do SIGIC

Execute `python3 codigo_fonte.py`, selecione **5** e informe `nominal`, `falha` ou `escassez`. A simulação trabalha com dados sintéticos e mantém intactas as conexões da rede de referência.

| Cenário | Energia disponível | Demanda total | Rota até o suporte médico | Perda estimada |
| --- | ---: | ---: | --- | ---: |
| Nominal | 150 kWh | 80 kWh | Armazenamento → Controle → Suporte Médico (3 km) | 7,68 kWh |
| Falha da ligação Controle–Suporte Médico | 150 kWh | 80 kWh | Armazenamento → Habitação → Suporte Médico (5 km) | 19,2 kWh |
| Escassez | 40 kWh | 80 kWh | Armazenamento → Controle → Suporte Médico (3 km) | 1,47 kWh |

Na escassez, o sistema aloca 35 kWh a Controle, Habitação e Suporte Médico. A Produção de Oxigênio fica sem cobertura energética e gera alerta crítico. A opção **3** verifica uma condição diferente: se a ligação Controle–Produção de Oxigênio cair, o módulo fica sem caminho até o armazenamento.

A alocação usa demandas fixas e atende cargas essenciais primeiro. As perdas são estimadas separadamente sobre a energia alocada, para comparar alternativas neste cenário didático. A opção de rota usa distância em km. A distribuição e as perdas usam energia em kWh por intervalo. A base de dados não inclui medições de uma rede elétrica real.
