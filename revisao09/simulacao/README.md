# O que as simulações permitem testar

[Curvas brutas, arquivos de entrada e registros em ZIP](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Simulacoes_UDR.zip) · [Resumo numérico](resultados/resumo.json) · [Fonte no LTspice](Fonte_LTspice.cir) · [Fonte no ngspice](fonte.cir) · [Modelo de rede](rede.cir) · [162 combinações analíticas](resultados/limites_dcm.csv)

A hipótese de um flyback com 31, 4 e 3 espiras, retificador no retorno e um elevador síncrono sustenta as duas saídas no cenário simulado. As referências de 22 V e 54 V foram impostas aos controladores substitutos. Obter tensões próximas delas demonstra a coerência desse cenário e não identifica o circuito de fábrica.

**Uso exclusivo em simulação.** Não se deve fabricar, energizar ou selecionar componentes de reposição com base nestes arquivos. Não foram medidos os componentes da placa. O modelo também não testa partida a frio, surto, isolação, falhas, curto-circuito, comportamento térmico, EMI, saturação, avalanche ou estabilidade da malha real.

### Ensaios complementares com modelos de componentes

Nos [16 ensaios com os modelos da TI](fabricante/README.md), uma amostra antes de L7 e outra depois produziram a mesma tensão nominal com divisores diferentes. O LM5121 alimentado por 22 V fixos reproduziu o mínimo do degrau em 54 V com diferença menor que 3 mV. A resposta após o mínimo e uma rampa com a saída descarregada evidenciam os limites dessa comparação. Os dados a seguir preservam o cenário de controle matemático usado como referência no filme.

Os [ensaios de microscopia](microscopia/README.md) investigam o filtro com 330 nF e 100 nF e a possível chave HCI70R600. O [estudo do retorno pelo fio preto de T1](retorno/README.md) trata de D6, da hipótese de proteção por D11 e do efeito de carregar a porta da chave. Ao reduzir o passo máximo e a tolerância, um pico de 89,85 V passa para 114,43 V. O efeito depende do modelo. No circuito do filme, o pico no mesmo ponto varia menos de 0,3 V.

## 1 · O que mudaria se os dois eletrolíticos estivessem em paralelo

A ponte alimenta uma carga de potência constante por 120 ms. Os capacitores iniciam carregados. A impedância de entrada foi reduzida a 2 Ω. São tomadas as três últimas oscilações completas da rede. A coluna de ondulação é a diferença entre máximo e mínimo do barramento.

| Rede | Potência CC | Capacitância | Mínimo | Máximo | Ondulação |
|---|---:|---:|---:|---:|---:|
| [100 V · 50 Hz](resultados/ac100.csv) | 42 W | 101 µF | 113,59 V | 138,87 V | 25,28 V |
| [110 V · 60 Hz](resultados/ac110.csv) | 30 W | 101 µF | 139,06 V | 153,03 V | 13,97 V |
| [127 V · 60 Hz](resultados/ac68.csv) | 30 W | 68 µF | 159,37 V | 177,41 V | 18,04 V |
| [127 V · 60 Hz](resultados/ac127.csv) | 30 W | 101 µF | 164,83 V | 177,05 V | 12,22 V |
| [127 V · 60 Hz](resultados/ac42.csv) | 42 W | 101 µF | 159,97 V | 176,88 V | 16,90 V |
| [220 V · 60 Hz](resultados/ac220.csv) | 30 W | 101 µF | 301,13 V | 308,42 V | 7,30 V |
| [230 V · 50 Hz](resultados/ac230.csv) | 30 W | 101 µF | 314,41 V | 322,78 V | 8,38 V |
| [240 V · 50 Hz](resultados/ac240.csv) | 42 W | 101 µF | 325,62 V | 336,78 V | 11,16 V |

A comparação de 68 µF com 101 µF mantém todas as demais condições. A ondulação cai cerca de 32%. No primeiro caso o segundo ramo usa 1 nF residual para conservar a mesma topologia numérica. A queda calculada pela energia do reservatório considera descarga durante meio período inteiro. A simulação inclui o tempo de recarga.

![Tensão de entrada, pulsos da ponte e barramento com duas capacitâncias](resultados/entrada.png)

## 2 · Como T1 transfere energia

O modelo elétrico usa um transformador ideal de três enrolamentos, uma indutância magnetizante e dispersão concentrada no primário. Foram usados os valores médios da [Semitel, p. 7](https://www.semitelint.com/download_detail_74e1jUltPYLMrhzK6ECpi3re4poKWQueoWqFWS6Z4BA#page=7). O enrolamento entre 3 e 5 mede 706,4 µH no conjunto de referência. Para o primeiro cenário, 703,06 µH representam a magnetização e 3,34 µH a dispersão. As resistências nos três ramos são 120,18, 8,31 e 53,76 mΩ. O ponto 4 interno aparece como uma leitura de tensão. A folha de cobre não é um enrolamento de potência.

No cenário de 127 V, a mediana temporal do fio preto é +42,80 V em relação a SEC durante o comando ativo de XQ1. Durante a transferência por D6 é −0,58 V. O fio branco é o positivo proposto. O auxiliar simulado entrega cerca de 16,50 V à carga de controle. Como verificação independente, a razão de 3 para 4 e quedas ilustrativas de 0,55 V dão (22 + 0,55) × 3/4 − 0,55 ≈ 16,36 V.

![Transferência de energia e efeito da dispersão de T1 sobre o dreno](resultados/transformador.png)

### Sensibilidade da chave e do grampo

A tabela abaixo conserva a chave equivalente usada no primeiro ensaio. As micrografias M11 a M14 deram origem a [19 testes do filtro de entrada e da curva de saída do provável HCI70R600](microscopia/README.md). Com a segunda chave, os picos simulados a 127 V foram de 430 V e 695 V para as mesmas duas dispersões de T1. Valores diferentes de C2 chegaram a ultrapassar a faixa do modelo. Consulte o estudo complementar para interpretar esse limite.

A simulação comutada começa no pico da rede, com os capacitores pré-carregados. A janela é de 8 ms, com estatísticas de 6 a 8 ms. Todos os cenários desta tabela usam 60 Hz, inclusive o de 230 V. O cálculo do pico de dreno é relativo a HOT. A potência do grampo considera a soma das perdas em R37 e R38, ambos de 261 kΩ.

| Entrada | Dispersão de T1 | V22 média | V54 média | Pico no dreno | R37 e R38 |
|---|---:|---:|---:|---:|---:|
| [127 V](resultados/fly_nominal.csv) | 3,34 µH | 21,960 V | 53,968 V | 435,7 V | 0,50 W |
| [230 V](resultados/fly_rede230.csv) | 3,34 µH | 21,955 V | 53,969 V | 580,1 V | 0,50 W |
| [127 V](resultados/fly_limite.csv) | 25 µH | 21,961 V | 53,968 V | 656,0 V | 1,72 W |

Cada curva de pico preserva os passos adaptativos de tempo no entorno do maior valor encontrado entre 6 e 8 ms. Os arquivos de [127 V](resultados/pico_nominal.csv), [230 V](resultados/pico_rede230.csv) e [dispersão máxima](resultados/pico_limite.csv) usam como instante zero o cruzamento descendente de 50% do comando da chave. Os máximos podem ocorrer em ciclos diferentes. A janela de três ciclos em `fly_*.csv` permite observar a forma da onda e não necessariamente contém o pico do ensaio inteiro.

O último caso substitui apenas a dispersão pelo limite da ficha, mantendo a indutância total. Aumentam as perdas previstas e o esforço na chave mesmo com as saídas reguladas. O valor de C2, a capacitância da chave, o diodo, a dispersão real e o leiaute influem nesse resultado. A frequência de 65 kHz é um cenário escolhido. Os 100 kHz da Semitel referem-se ao ensaio de indutância.

## 3 · Como o elevador responde a um aumento de carga

No [degrau de carga](resultados/degrau_nominal.csv), o ramo de 22 V alimenta 44 Ω. Aos 1,5 ms, somam-se 270 Ω em paralelo com os 180 Ω da saída elevada. A carga efetiva passa a 108 Ω. A 54 V isso corresponde a 0,30 → 0,50 A. O mínimo da saída elevada é 52,85 V perto de 1,95 ms. Nos últimos 2 ms o modelo fornece médias de 10,96 W e 26,97 W nas duas cargas. Esses valores são estímulos de estudo.

O [elevador](resultados/elevador.csv) usa 250 kHz e XL2 de 120 µH. O caso ideal em condução contínua prevê D = 1 − 22/54 ≈ 59,26% e ΔI = 22 × D / (120 µH × 250 kHz) ≈ 0,435 A. O ngspice encontrou 59,69% e 0,443 A pico a pico na janela final. A corrente de pico de 1,467 A produz cerca de 44 mV em 30 mΩ. O [LM5121, p. 7](https://www.ti.com/lit/ds/symlink/lm5121.pdf#page=7) tem limiar típico de 75 mV. O limite por ciclo e as proteções reais não são reproduzidos. O comando usa [tempo morto de aproximadamente 40 ns](resultados/pausa.csv). A janela ao redor da comutação contém um ponto a cada nanossegundo. A verificação contou 1.000 bordas em cada saída, em 500 períodos, sem sobreposição dos comandos.

![Comandos, corrente em XL2 e tensão de saída durante o degrau](resultados/elevador.png)

## 4 · Controles, hipóteses e comparação numérica

O arquivo [fonte.cir](fonte.cir) é uma redução funcional da placa. O modelo não é exportado automaticamente do esquema. O circuito do primário usa regulação matemática do pico de corrente, filtro de atraso de 3,3 kΩ e 22 nF, integrador e antecipação da tensão do barramento. U7, U8 e U4 estão representados pela função de controle. O elevador usa um divisor ilustrativo de 440 kΩ e 10 kΩ, compensação proporcional e integral, uma realimentação da corrente e duas portas com resposta suavizada. Não se inferiram os ganhos reais. O fio preto tem um retificador equivalente e uma capacitância parasita de teste `Cpar` de 150 pF. A capacitância `Cdesac` de 100 nF representa de forma agregada os três cerâmicos C25, C33 e C34 entre o fio branco e SEC. O valor individual de cada um é desconhecido. A opção U9 e o supressor D11 não entram no ensaio.

C2 de 2,2 nF, C17 de 470 pF, capacitância efetiva da chave de 60 pF, resistências parasitas, tempos mortos, carga auxiliar, características dos diodos e indutâncias dos filtros são aproximações. O resistor de 1 GΩ referencia o lado isolado apenas para o cálculo. PL2 e o filtro final são representados por equivalentes diferenciais. L6, L9 e PL1 não têm modelo de modo comum. Os valores constam nos dois arquivos de simulação. Os modelos de partida, a frequência e os controles proprietários não estão disponíveis.

| Grandeza no caso de 127 V | ngspice 42 | LTspice 26.2.1 |
|---|---:|---:|
| Média em 22 V | 21,9605 V | 21,9598 V |
| Média em 54 V | 53,9682 V | 53,9676 V |
| Pico no dreno | 435,65 V | 436,95 V |
| Alimentação auxiliar | 16,5028 V | 16,5072 V |
| Mínimo no degrau de 54 V | 52,8503 V | 52,8496 V |
| Pico de corrente em XL2 | 1,4670 A | 1,4661 A |

A diferença entre os dois simuladores fica abaixo de 0,30% nas oito comparações gravadas. Isso verifica a implementação numérica das mesmas hipóteses. Em uma etapa distinta, a [varredura de 162 combinações](resultados/limites_dcm.csv) usa a energia de um ciclo ideal, um vale de barramento aproximado e desmagnetização completa. Em cinco casos a soma das frações de carga e descarga ultrapassa a unidade. Nessas linhas, marcadas como fora de DCM, a fórmula descontínua deixa de ser válida.

## Repetir

Na raiz, `./dm bancada --lt` roda o ngspice, compara o LTspice e recria os gráficos. Sem o parâmetro `--lt`, só a comparação externa é omitida. `--reaproveitar` permite reusar dados completos com circuitos idênticos em `.local/r09/validacao`. Os CSV usam ponto decimal, separador ponto e vírgula, segundos, volts e ampères. Os CSV compactos foram reamostrados para apresentação. As estatísticas usam os passos adaptativos originais com integração no tempo.

Depois da execução com os dois simuladores, `./dm dados-spice` cria `resultados/Simulacoes_UDR.zip`. O [empacotador](pacote.py) preserva os pontos em passo adaptativo de cada arquivo RAW, os circuitos e os registros dos 11 ensaios do ngspice e do ensaio no LTspice. Ele retira o caminho pessoal do cabeçalho e dos registros e verifica por SHA-256 a releitura de todos os arquivos reunidos no ZIP.

As equações de referência podem ser confrontadas com a [nota de aplicação do elevador da TI](https://www.ti.com/lit/an/slva372d/slva372d.pdf) e a [análise de conversores flyback da TI](https://www.ti.com/lit/ab/slvafj5/slvafj5.pdf). A [documentação da revisão](../README.md) explica as ligações e os outros diagramas consultados.
