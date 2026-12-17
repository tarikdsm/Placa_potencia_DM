# O que as micrografias mudam na simulação

[Baixar os 19 circuitos, dados brutos e registros](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Microscopia_UDR.zip) · [Resumo numérico](resultados/resumo.json) · [Abrir a inspeção offline](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Inspecao_UDR.html) · [Fotografias e evidências](https://github.com/tarikdsm/Placa_potencia_DM/tree/placa-09/revisao09#capacitores-cinza-e-chave-colada-a-t1)

**O mesmo circuito pode sustentar as duas saídas e, ainda assim, exigir demais da chave.** Quando usamos os valores médios de T1 e o provável HCI70R600, o dreno atingiu cerca de 430 V. Com a dispersão no limite da ficha de T1, o cálculo chegou a 695 V. Em algumas combinações, a tensão simulada ultrapassou os 700 V da ficha do transistor. O modelo perde validade nessa região. Não há medição de sinal na placa, nem simulação de ruptura, destruição, proteção completa ou isolação. Não use estes resultados para fabricar, energizar ou reparar a fonte.

## 1 · Os dois capacitores cinza

Em M11 lê-se 0,33 µF e em M12, 0,1 µF. A classe X2 é compatível com o uso entre as linhas de entrada. O [catálogo MPX2 da Europtronic, p. 4](https://datasheet.datasheetarchive.com/originals/crawler/europtronic.com/9397513deee6a11db9c4964979c6d17c.pdf#page=4) ajuda a associar 330 nF ao passo maior, S7–S9, e 100 nF a S11–S13. O circuito proposto coloca o primeiro em C23, seguido de XL1 e de XC5. O posicionamento vem da geometria e do cobre.

![Curvas de perda de inserção do filtro para diferentes terminações e valores de indutância](resultados/entrada.png)

A análise em frequência aplica uma fonte de 1 V a uma **rede de teste em modo diferencial**. XL1 aparece como a indutância da malha entre os dois capacitores, não como sua indutância de modo comum. A resistência estimada da bobina é 0,24 Ω, a de cada capacitor é 0,08 Ω e R72 e R73 formam um ramo de 2 MΩ. O primeiro conjunto usa um gerador de 50 Ω com carga de 50 Ω. Os três valores de indutância servem para revelar a sensibilidade do resultado. Nenhum deles foi lido em XL1.

A perda de inserção é `20 log₁₀(|Vsem filtro| / |Vcom filtro|)`, mantendo o mesmo gerador e a mesma carga. Os cálculos pontuais da tabela usam as frequências exatas, enquanto o [CSV](resultados/filtro.csv) contém 901 frequências em escala logarítmica para cada circuito.

| Indutância da malha | 65 kHz | 150 kHz | 250 kHz |
|---|---:|---:|---:|
| 5 µH | 12,53 dB | 16,65 dB | 8,58 dB |
| 20 µH | 10,60 dB | 13,35 dB | 33,61 dB |
| 80 µH | 5,76 dB | 33,40 dB | 47,67 dB |

O aumento da indutância desloca a ressonância. Um valor maior não aumenta a atenuação em toda a faixa. A verificação independente usa a impedância em paralelo de XC5 e da carga, soma XL1 em série e inclui C23 e o ramo de descarga na entrada. As tensões complexas de entrada e de saída diferiram menos de 10⁻¹² em termos relativos das obtidas no ngspice para os mesmos elementos ideais.

**Como testar a ordem dos capacitores?** Fixamos a malha em 20 µH e invertemos apenas os capacitores. Com 50 Ω nos dois lados, a maior diferença foi 0,00016 dB. Com 2 Ω no gerador e 500 Ω na carga, chegou a 22,60 dB. Nessa segunda configuração, o pico da saída se deslocou de cerca de 115 para 61 kHz. Esses valores de terminação são exemplos. Uma perda negativa significa elevação da tensão sobre a carga na vizinhança da ressonância. O modelo não reproduz a impedância da ponte sob comutação, o caminho de modo comum, a indutância dos terminais ou um ensaio de emissão eletromagnética.

Em baixa frequência, se as duas peças estiverem praticamente em paralelo, a soma é 430 nF. A corrente reativa ideal `2πfCV` vale 20,6 mA a 127 V e 60 Hz ou 31,1 mA a 230 V e 50 Hz. É a corrente entre as linhas na aproximação senoidal, distinta da corrente de fuga para o gabinete.

## 2 · O que significa 18 pF no provável HCI70R600?

O sufixo de M13 e M14 e a aba sem furo são compatíveis com a [ficha da SemiHow, pp. 1–3 e 7](https://www.semihow.com/admin/product2/down.php?prdcode=2401120082&no=1#page=3). Ainda falta ler o início do código sem ambiguidade. No ensaio da página 2, **18 pF é uma capacitância de pequeno sinal a 400 V, com a porta na fonte e a 1 MHz**. A figura 5 indica capacitâncias de centenas ou milhares de pF em tensões menores. A [nota técnica da Infineon sobre Coss e energia](https://community.infineon.com/t5/Knowledge-Base-Articles/FAQ-MOSFET-Output-Capacitance-Coss/ta-p/374758) explica essa distinção.

![Capacitância, carga e picos do dreno nos dois cenários de dispersão de T1](resultados/chave.png)

Extraímos 14 pares aproximados de tensão e capacitância da curva típica, de 0 a 700 V. Os [pontos e as integrais](resultados/capacitancia.csv) usam interpolação linear por trechos. Para explicitar a incerteza de leitura, as últimas colunas também mostram a integral de uma interpolação linear no logaritmo da capacitância. O primeiro trecho, de 0 a 10 V, pesa muito na carga total. A precisão impressa no CSV é numérica.

| Resultado até 400 V | Trechos lineares em C | Trechos lineares em log C | 18 pF constantes |
|---|---:|---:|---:|
| Carga, integral de C em relação à tensão | 50,09 nC | 46,54 nC | 7,20 nC |
| Energia, integral de V × C em relação à tensão | 2,32 µJ | 2,28 µJ | 1,44 µJ |

A capacitância fixa que reproduz a carga até 400 V seria de cerca de 125 pF no primeiro cálculo. A que reproduz a energia seria de apenas 29 pF. Usar um único valor para as duas grandezas distorce a transição.

### Como a carga entra no ngspice

O programa gera uma expressão contínua de carga integrando exatamente cada segmento de C em função de V. Uma fonte controlada converte a carga em nC em uma tensão auxiliar de mesmo valor numérico. Um capacitor de 1 nF e uma fonte de medida dão a corrente `dQ/dt`. Uma fonte controlada a reflete entre dreno e fonte de XQ1. O diodo interno de XQ1 perde a capacitância de junção do modelo genérico para evitar a contagem dupla. As três chaves do elevador mantêm o modelo inicial nestes testes.

Antes de aplicar a expressão à fonte, o circuito `rampa` sobe de 0 a 700 V e retorna, com o terminal fonte mantido 15 V acima da referência do ensaio. As integrais de corrente e de potência nos dois sentidos recuperam 55,39 nC e 5,22 µJ. O programa compara o resultado com uma segunda integração, por trapézios para a carga e por Simpson para a energia. Verifica também cada vértice e o retorno da carga a zero. Esse teste verifica a implementação matemática, sem validar um exemplar físico.

## 3 · O pico que as tensões de saída não revelam

O ponto de partida é o [circuito integrado do filme](https://github.com/tarikdsm/Placa_potencia_DM/blob/placa-09/revisao09/simulacao/fonte.cir). Mantemos 60 Hz em todas as linhas desta comparação, rede inicialmente no pico, capacitores pré-carregados, 44 Ω em 22 V e um degrau de carga nominal de 0,30 para 0,50 A em 54 V. Analisamos os instantes de 6 a 8 ms. O controlador de U4 continua matemático. O filtro da seção 1 foi testado separadamente para preservar as mesmas condições nos dois modelos da chave.

| Rede | Dispersão de T1 | Pico no dreno, modelo inicial | Pico com a curva e 0,52 Ω | Saídas médias com a curva | Potência média em R37 + R38 |
|---|---:|---:|---:|---:|---:|
| 127 V | 3,34 µH | 436 V | [430 V](resultados/pico_carga.csv) | 21,958 V / 53,968 V | 0,47 W |
| 230 V | 3,34 µH | 580 V | [566 V](resultados/pico_alta.csv) | 21,982 V / 53,970 V | 0,45 W |
| 127 V | 25 µH | 656 V | [695 V](resultados/pico_dispersao.csv) | 21,960 V / 53,971 V | 1,92 W |

A dispersão de 3,34 µH é a média de cinco amostras da [Semitel, ATQ27-455](https://www.semitelint.com/download_detail_74e1jUltPYLMrhzK6ECpi3re4poKWQueoWqFWS6Z4BA#page=4). A de 25 µH é um limite do ensaio de referência. A resistência nominal de condução foi trocada de 0,32 para 0,52 Ω, valor típico da ficha do candidato a 10 V de porta e 2,2 A de dreno. O comando permanece normalizado, sem modelo físico da porta.

Para separar os efeitos, a 127 V e 3,34 µH, trocar apenas a resistência manteve o pico praticamente em 436 V. Com a nova resistência, a capacitância fixa de 18 pF sem junção adicional produziu 427 V. Com a curva integrada chegou a 430 V. A proximidade dos últimos dois picos não significa que os modelos armazenem a mesma energia.

### Até onde faz sentido interpretar o resultado

R37 e R38 exibem 2613. Em paralelo, dois resistores de 261 kΩ equivalem a 130,5 kΩ. A foto não revela o valor de C2. Para 127 V e 25 µH, mantendo a mesma malha de controle e só trocando C2, obtivemos os seguintes resultados.

| C2 de teste | Pico de VDS | Leitura |
|---|---:|---|
| [1 nF](resultados/pico_c2_baixa.csv) | 711 V | O modelo extrapolou a ficha. |
| [2,2 nF](resultados/pico_dispersao.csv) | 695 V | Muito próximo do limite da referência. |
| [4,7 nF](resultados/pico_c2_alta.csv) | 687 V | Ainda depende das perdas e parasitas desconhecidas. |

No teste [combinando 230 V e 25 µH](resultados/pico_extremos.csv) com C2 de 2,2 nF, o modelo matemático chegou a 818 V. **Não interpretar 711 V ou 818 V como previsões da placa real.** A implementação mantém a capacitância no último valor da curva fora do intervalo amostrado e não inclui avalanche nem o comportamento real de U4, D10 e das demais proteções. Esses casos mostram a incompatibilidade de algumas suposições com o componente proposto. Não revelam uma falha na unidade e tampouco permitem especificar um capacitor de reposição.

### Resolução numérica

| Passo máximo e tolerância relativa | Pico com 3,34 µH | Pico com 25 µH |
|---|---:|---:|
| 40 ns · 0,0004 | 429,61 V | 695,32 V |
| 20 ns · 0,0002 | 427,97 V | 695,44 V |
| 10 ns · 0,0001 | 425,92 V | 695,72 V |

No primeiro cenário há uma variação de cerca de 3,7 V com a resolução. Os centésimos servem para conferir a execução. Não há evidência de convergência nessa precisão. O filme e o visualizador usam a primeira linha por ser a configuração do circuito de referência.

A 10 ns, pontos de quebra simultâneos das rampas de 65 e 250 kHz provocaram interrupção em 5,2 ms. Os ensaios completos de 10 ns atrasam o início do oscilador do elevador e a sua janela em 1 ps, sem mudar a frequência. Em três RAW ocorrem de duas a quatro repetições do mesmo instante em precisão dupla. O programa registra a contagem, recusa retrocessos e exige que o desvio entre pontos coincidentes seja menor ou igual a 0,001 nas unidades de cada canal. O peso temporal dos pares coincidentes é zero. Nas janelas dos picos, todos os instantes são estritamente crescentes.

## Reproduzir e conferir

Na raiz do projeto, com Python 3.11, NumPy 2, Matplotlib e ngspice 42, execute um dos comandos abaixo. As entradas expandidas e os resultados completos ficam em `.local/r09/micro/`. O ZIP reúne 6 varreduras de frequência, 1 teste de carga da chave e 12 simulações de 8 ms, com os respectivos registros e o manifesto SHA-256.

```bash
./dm micro
./dm micro --conferir --pacote
./dm micro --refazer
```

O [código dos ensaios](https://github.com/tarikdsm/Placa_potencia_DM/tree/placa-09/revisao09/simulacao/microscopia) inclui os pontos de referência em `chave.py`, o circuito diferencial em `filtro.cir`, o teste por impedâncias em `filtro.py` e os critérios de integridade em `ensaiar.py`. Use os CSV para conferir os picos ou visualize as [curvas interativas](https://github.com/tarikdsm/Placa_potencia_DM/tree/placa-09/revisao09/inspecao).
