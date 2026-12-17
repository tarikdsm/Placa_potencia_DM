# O fio preto do ATQ27 e a tensão sobre D6

**[Circuitos e séries completas de 52 ensaios](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Retorno_UDR.zip)** · [Picos por caso](resultados/picos.csv) · [Picos por ciclo](resultados/ciclos.csv) · [Resumo e hashes](resultados/resumo.json) · [Inspeção 3D](https://github.com/tarikdsm/Placa_potencia_DM/tree/placa-09/revisao09/inspecao)

**Duas fontes simuladas podem entregar os mesmos 22 V e impor esforços bem diferentes a D6.** Em quatro ensaios com 230 V de entrada e passo máximo de 40 ns, o pico simulado variou de 76,45 a 125,80 V. As médias da saída ficaram entre 21,95 e 21,99 V. A inscrição `DX` em D11 permite investigar a hipótese de um supressor. Nem a inscrição sozinha nem a forma de onda identificam essa peça.

**A precisão do cálculo altera a interpretação.** No ensaio com Coss variável, um pico de 89,85 V passa para 114,43 V ao refinar a integração. A [seção 5](#5--quanto-do-resultado-depende-do-cálculo) compara as configurações. As tabelas das seções 1 a 4 mostram os casos de referência a 40 ns para o circuito completo.

O proprietário localizou o fio preto em T1_BLACK, S32. No circuito proposto ele chega à aba de D6. As outras duas ilhas de D6 ficam no retorno SEC. A curva `inversa_V` mede `V(T1_BLACK) − V(SEC)`. Quando XQ1 conduz no primário, a tensão do enrolamento se soma à do capacitor do fio branco nessa medida. O valor positivo bloqueia D6. Na transferência de energia ao secundário a polaridade se inverte e o diodo pode conduzir.

Todos os números aqui vêm de simulação. **Os picos não estabelecem uma margem de operação, um componente de reposição ou segurança para uso da placa.**

## 1 · A mesma carga com versões diferentes de XQ1

![Tensão inversa no fio preto, duas hipóteses de proteção e efeito da capacitância](resultados/retorno.png)

Nos quatro casos centrais, usamos 230 V eficazes a 60 Hz, a dispersão de 3,34 µH, o mesmo retificador Dret e 150 pF adicionais em paralelo. O ramo de D11 está ausente. A coluna de 100 V é uma comparação numérica inspirada na leitura parcial de D6. O limite da peça real é desconhecido.

| Caso | Representação da chave do primário | Maior tensão inversa | Ciclos acima de 100 V em 130 |
|---|---|---:|---:|
| `a230` | Chave instantânea do filme, 0,32 Ω e 60 pF | 125,80 V | 130 |
| `aq230` | Chave instantânea, 0,52 Ω e Coss variável | 89,85 V | 0 |
| `ag230` | Canal de nível 1, porta de 10 V com 25 Ω | 80,50 V | 0 |
| `ah230` | Mesmo canal e 50 Ω | 76,45 V | 0 |

Para separar os efeitos, aumentamos só a resistência de 0,32 para 0,52 Ω no circuito do filme. O pico mudou para 125,84 V (`ar230`). Com 0,32 Ω e o modelo de carga variável, o resultado foi 89,54 V (`ac230`). A forma de representar a carga de saída da chave teve o maior efeito entre essas duas mudanças. A representação variável também retira a capacitância de junção adicional do diodo de corpo, já incluída em Coss.

Em 127 V, os máximos sem D11 foram 86,83 V para `a127`, 62,27 V para `aq127` e 52,66 V para `ah127`. Os circuitos partem com capacitores pré-carregados. As curvas mostram o degrau de carga já aplicado. Cada janela começa no ciclo de maior pico do **respectivo** ensaio. A fase das oscilações remanescentes do ciclo anterior pode mudar. [Comparar modelos de XQ1 em CSV](resultados/modelos.csv).

## 2 · O que a marca DX permite testar

O emblema das [micrografias M03 e M04](https://github.com/tarikdsm/Placa_potencia_DM/blob/placa-09/fotos/microscopia.csv) parece o mesmo em D6 e D11. A marca de dois caracteres `DX` coincide com um SMBJ90CA bidirecional nas tabelas da [Good-Ark, p. 2](https://www.goodark.com/specification/SMBJ10A%20thru%20SMBJ220CA.pdf#page=2) e da [Liown, p. 2](https://www.liownsemi.com/upload/file/contents/2024/08/66d16225c52ee.pdf#page=2). Nenhum dos dois logotipos foi confirmado na placa.

A tabela indica 90 V de tensão contínua de trabalho, uma faixa de 100 a 111 V a 1 mA e tensão máxima de limitação de 146 V a 4,1 A no pulso especificado. Construímos duas curvas **ilustrativas** simétricas ligando cada extremo da faixa ao mesmo ponto de 146 V. Para um extremo `B`, usamos `Rd = (146 − B) / (4,1 − 0,001)` e `Vk = B − 0,001 × Rd`. Acima de `Vk`, o módulo da corrente é `(|V| − Vk) / Rd`. Abaixo dele, o modelo não conduz.

| Caso a 230 V, chave do filme | D11 a 1 mA | Tensão máxima | Corrente de pico no ramo | Potência média no ramo |
|---|---:|---:|---:|---:|
| `a230` | Ausente | 125,80 V | — | — |
| `b230` | 100 V | 113,99 V | 1,248 A | 25,91 mW |
| `c230` | 111 V | 118,62 V | 0,894 A | 13,27 mW |

O primeiro circuito fica mais de 100 V acima de SEC por até **5,78 ns** de cada vez. Isso é muito mais curto que a forma de onda de 10/1000 µs especificada para o supressor. Os extremos de uma tabela não formam uma curva medida de um único exemplar. O ensaio não considera indutância da montagem, aquecimento, atraso de resposta nem energia admissível para pulsos repetidos. A potência média integra `V × I` nos instantes do RAW. Não é uma previsão térmica. [Tensões e correntes em CSV](resultados/supressor.csv).

A capacitância total externa ao modelo de D6 foi variada independentemente do limitador. Com 50, 150 e 450 pF, os máximos de `a50p`, `a230` e `a450p` foram 126,80, 125,80 e 123,07 V. Com o limitador de 100 V, os casos correspondentes `b50p`, `b230` e `b450p` levaram a 11,64, 25,91 e 55,12 mW no ramo. A capacitância real da montagem, inclusive a de D11, não foi medida.

Nos ensaios a 40 ns com as outras representações de XQ1 e Dret, o modelo de D11 não conduziu na janela salva. Adicionar o ramo altera a matriz do simulador e pode alterar também o histórico antes do intervalo salvo. Pequenas diferenças de pico entre casos com corrente nula nessa janela não constituem evidência de limitação.

## 3 · O que muda quando a porta leva tempo para carregar

![Acionamento e resposta do canal com duas resistências equivalentes](resultados/comutacao.png)

A [ficha do provável HCI70R600, pp. 2, 3 e 5](https://www.semihow.com/admin/product2/down.php?prdcode=2401120082&no=1) permite testar a ordem de grandeza dos tempos. O [modelo exploratório](https://github.com/tarikdsm/Placa_potencia_DM/blob/placa-09/revisao09/simulacao/retorno/porta.py) usa um canal NMOS de nível 1 com limiar de 3,5 V, coeficiente de 4,5 A/V², largura e comprimento iguais e resistências de 0,475 Ω no dreno e 0,01 Ω na fonte. O ajuste aproxima as figuras 1 e 2 e a resistência ligada típica de 0,52 Ω. O coeficiente e as dimensões elétricas do canal não são medições da pastilha.

A 400 V, a ficha dá Ciss de 680 pF e Crss de 3,1 pF. Adotamos Cgs de 677 pF. Para representar a realimentação pelo dreno, a função `qm(v)` descreve uma aproximação da carga entre dreno e porta em nC, com `v` em volts.

- Para `v ≥ 0`, `qm = 0,0031 × v + 3,464 × (1 − exp(−v/10))`. A derivada tende a 3,1 pF em tensão alta e a carga a 560 V é 5,2 nC.
- Para `v < 0`, `qm = 0,48 × v`. Esse trecho e a escala de 10 V foram escolhidos para aproximar a curva de carga da figura 6. A carga de Miller fornecida pelo fabricante foi obtida num ensaio com corrente e tensões variáveis. A aproximação estática não reproduz todos os pontos dessa curva.
- O circuito usa a [integral de Coss](https://github.com/tarikdsm/Placa_potencia_DM/tree/placa-09/revisao09/simulacao/microscopia) entre dreno e fonte, desconta `qm(Vds)` desse ramo e coloca `qm(Vdg)` entre dreno e porta. Assim, com porta e fonte unidas, o dreno continua vendo a carga total anterior.

O primeiro controle foi o circuito resistivo da figura 13, com 350 V, resistência de carga de 350/3,3 Ω e comando de 0 a 10 V com bordas de 1 ns. Adotamos os cruzamentos de 90% e 10% de 350 V. Medimos o atraso inicial a partir de 1 V na subida da excitação e o de desligamento a partir de 9 V na descida.

| Referência | Atraso ao ligar | Subida | Atraso ao abrir | Descida |
|---|---:|---:|---:|---:|
| Típicos da ficha a 25 Ω | 25 ns | 19 ns | 87 ns | 18 ns |
| `referencia25` | 10,04 ns | 8,02 ns | 51,12 ns | 9,29 ns |
| `referencia50` | 19,00 ns | 15,21 ns | 98,43 ns | 17,93 ns |

Com 25 Ω o modelo comuta rápido demais. Dobramos a resistência total de acionamento para estudar uma transição mais lenta, próxima de alguns tempos típicos. **O valor de 50 Ω não foi atribuído a XSM1.** A alimentação real do controlador, a resistência interna e os caminhos de descarga são desconhecidos. A simulação calculou cerca de 15,3 nC na entrada e 1,71 V sobre o canal ligado nessa bancada resistiva. [Comparar Vgs, Vds e a tensão no fio preto no modelo completo](resultados/chaves.csv).

## 4 · E se D6 tiver outra capacitância?

Os dois terminais estreitos e a aba mais larga de D6 justificam comparar a disposição de contatos do [Nexperia PMEG100T100ELPE-Q, pp. 2 e 4](https://assets.nexperia.com/documents/data-sheet/PMEG100T100ELPE-Q.pdf#page=2). A tabela de marcação da Nexperia indica `100T`. Em M03 lemos `10T100`. **Esse retificador serve apenas de referência numérica.** O arranjo de dois ânodos e cátodo comum é compatível com a interpretação da placa, mas não identifica o fabricante, a tecnologia ou a tensão nominal de D6.

Alteramos somente D6. D108 mantém o modelo anterior. Ajustamos a expressão de junção `Cj = Cjo / (1 + Vr/Vj)^M` aos 850 pF a 1 V e 240 pF a 10 V, conservando `Vj = 0,48 V`. Isso dá `Cjo = 1.759,35 pF` e `M = 0,646051`. A equação foi extrapolada fora desses pontos. Para a curva direta, fixamos `Is = 0,3 µA` e ajustamos por mínimos quadrados `Vf = N × Vt × ln(1 + I/Is) + Rs × I`. Os valores típicos de catálogo a 25 °C, com 1, 3, 5, 8 e 10 A, dão `N = 1,1318` e `Rs = 24,98 mΩ` ao usar a tensão térmica de 27 °C do simulador. O maior resíduo nesse ajuste fica abaixo de 9 mV.

| Chave do primário, sem D11 | D6 inicial | D6 alternativo |
|---|---:|---:|
| Chave do filme | 125,80 V | 145,63 V em `at230` |
| Coss variável e chave instantânea | 89,85 V | 137,71 V em `atq230` |
| Canal e porta, 50 Ω | 76,45 V | 96,49 V em `ath230` |

A tabela usa o mesmo passo máximo de 40 ns e tolerância relativa de 0,0004 em todos os casos. [Curvas dos dois retificadores](resultados/retificadores.csv). O modelo não simula avalanche, carga armazenada por recuperação reversa ou impedância das pistas. Resultados acima da tensão de ruptura da peça de comparação são extrapolações do modelo sem ruptura. A resposta real continua desconhecida.

### Um exemplo com o sufixo 10T100 em TO-277B

A [ficha do SL10T100, pp. 1 e 2](https://datasheet.lcsc.com/datasheet/pdf/79de421f737839b372625c6f3d1ddcd2.pdf?productCode=C2639944#page=1) mostra duas pernas para o ânodo e uma aba larga para o cátodo. O corpo mede de 3,8 a 4,2 mm por 5,3 a 5,5 mm. Contando as pernas, o comprimento total vai de 6,4 a 6,6 mm. As duas ilhas estreitas têm passo de 1,84 mm no desenho de montagem. O sufixo coincide com M03. O logotipo do documento difere do emblema visível e a ficha não estabelece uma correspondência inequívoca de marcação. O [catálogo da distribuidora](https://www.lcsc.com/product-detail/C2639944.html) inclui esse mesmo código.

O [relatório de uma fonte de referência de 60 W](https://da.cokinsemi.com/upload/7464/20240418195920778313.pdf#page=4) inclui esse retificador na saída de um flyback. Trata-se de um controlador de iluminação com outra tensão de saída. A comparação demonstra um uso documentado dessa família de retificadores e não estabelece a origem da fonte do UDR.

Usamos 0,38, 0,50 e 0,59 V a 1, 5 e 10 A. Com `Is = 1 µA`, o ajuste dá `N = 1,0298` e `Rs = 16,39 mΩ`. O maior resíduo é 7,23 mV, arredondado para cima. A ficha traz um só ponto de capacitância, 1.000 pF a 4 V e 1 MHz. Mantivemos `Vj` e `M` do ajuste anterior e obtivemos `Cjo = 4.233,44 pF`. Há outras curvas possíveis passando por esse ponto. O [cálculo dos parâmetros](https://github.com/tarikdsm/Placa_potencia_DM/blob/placa-09/revisao09/simulacao/retorno/retificadores.py) confere os valores dos dois modelos contra as entradas do simulador e os pontos de catálogo.

![Três modelos de D6, curvas diretas, capacitâncias e tensão inversa](resultados/diodos.png)

| Representação de XQ1 | Pico com o ajuste SL10T100, sem D11 |
|---|---:|
| Chave do filme | 151,19 V em `as230` |
| Chave instantânea e Coss variável | 95,98 V em `asq230` |
| Canal e porta de 50 Ω | 83,66 V em `ash230` |

Com o ajuste de 100 V em D11 e a chave do filme, o pico passa para 129,76 V. A corrente calculada chega a 2,65 A e a potência média no ramo é de 82,54 mW (`bs230`). Com o canal de 50 Ω e o mesmo ramo de D11, o pico ficou em 84,83 V, sem corrente no supressor durante a janela salva (`bsh230`). A tensão supera a faixa do modelo de catálogo e a região acima de 100 V é uma extrapolação sem ruptura.

Os marcadores indicam os pontos das fichas. Os três modelos combinam quedas diretas e capacitâncias diferentes. Seria incorreto atribuir a variação dos picos somente à capacitância. [Curvas do modelo SL10T100](resultados/comparar_sl.csv).

## 5 · Quanto do resultado depende do cálculo?

![Comparação da sensibilidade ao passo e à tolerância com dois modelos de XQ1](resultados/precisao.png)

O ngspice calcula cada trecho com passo adaptativo. Um teto de 40 ns permite intervalos muito menores ao redor da comutação. Aumentar a quantidade de amostras de **exibição** depois do ensaio não resolve os erros de integração. Executamos o próprio circuito com ajustes diferentes.

| Passo máximo | Tolerância relativa | Pico, chave do filme | Pico, Coss variável | Ciclos acima de 100 V com Coss variável |
|---|---:|---:|---:|---:|
| 40 ns | 0,0004 | 125,80 V | 89,85 V | 0 de 130 |
| 20 ns | 0,0002 | 125,97 V | 106,01 V | 13 de 130 |
| 10 ns | 0,0001 | 126,05 V | 112,88 V | 103 de 130 |
| 5 ns | 0,00005 | — | 114,43 V | 118 de 130 |

A [sobreposição em CSV](resultados/precisao.csv) inclui os máximos dos arquivos brutos. Os casos com 10 e 5 ns na tabela também atrasam o relógio do elevador em 1 ps para separar eventos simultâneos. Repetindo a série de Coss variável a 40 e 20 ns com o mesmo atraso, os máximos passam para 89,47 e 106,37 V (`aq40p` e `aq20p`). Essa diferença de menos de 0,4 V é pequena diante da variação total, de 24,58 V.

Com o atraso fixo de 1 ps e tolerância fixa de 0,0004, mudar somente o passo máximo de 40 para 5 ns já aumenta o pico de 89,47 para 113,81 V (`aq40p` e `aq5l`). Ao apertar a tolerância para 0,00005 mantendo os 5 ns, o pico chega aos 114,43 V. É preciso informar o passo, a tolerância **e** o tipo de chave ao comparar resultados. Os ensaios não demonstram convergência matemática nem provam que o componente real sofre essa tensão.


| Passo máximo com atraso de 1 ps | Tolerância 0,0004 | Tolerância 0,0001 |
|---|---:|---:|
| 40 ns | 89,47 V em `aq40p` | 94,56 V em `aq40t` |
| 10 ns | 112,63 V em `aq10l` | 112,88 V em `aq10` |

Reduzir só a tolerância alterou o máximo em 5,09 V na primeira linha e em 0,25 V na segunda. Com 2,5 ns e tolerância de 0,0004 (`aq2p5`), o pico foi 114,14 V e 121 dos 130 ciclos passaram de 100 V. Esse teto menor, mantendo a tolerância original, alterou o máximo de `aq5l` em 0,33 V.

### O resultado muda inclusive para D11

A comparação entre `bq230` e `bq5` responde por que isso importa. Com a integração original, o ramo de 100 V não conduz na janela. Com Coss variável e passo máximo de 5 ns há corrente no mesmo modelo de proteção. A saída de 22 V muda cerca de 21 mV.

| Passo máximo de 5 ns | Pico no fio preto | Pico no ramo de D11 | Potência média no ramo | Pulsos acima de 1 mA |
|---|---:|---:|---:|---:|
| `aq5` sem D11 | 114,43 V | — | — | — |
| `bq5` a 100 V | 108,27 V | 0,738 A | 4,623 mW | 338 |
| `cq5` a 111 V | 113,22 V | 0,261 A | 0,050 mW | 8 |

Uma única oscilação amortecida pode cruzar o nível de referência várias vezes no mesmo ciclo de T1. Cada par de cruzamentos delimita um pulso. Os maiores intervalos acima de 1 mA duraram 4,34 ns e 2,32 ns, respectivamente. As [duas curvas detalhadas](resultados/supressor_fino.csv) usam como origem o início do ciclo de maior tensão de cada caso. Os picos de corrente na tabela vêm da busca em **todos** os 130 ciclos.


### Comando de porta e estabilidade da simulação

O circuito tem rampas de 65 e 250 kHz. Os períodos coincidem a cada 200 µs. Algumas tentativas mais estritas foram interrompidas pelo ngspice com `Timestep too small`, tanto nas quebras de rampa quanto na transição de modelos ideais. Nenhuma série interrompida foi aproveitada. Os ensaios a 2,5 ns com tolerâncias de 0,000025 e 0,00005 e o ensaio a 40 ns com tolerância de 0,00005 não terminaram. A tabela informa as combinações que terminaram.

Para avaliar o canal a 50 Ω com maior precisão, usamos também comparadores contínuos com tangente hiperbólica. Uma janela auxiliar define a borda de subida do comando primário em 2 ns. A descida do comando atravessa de 90% a 10% em aproximadamente 1,69 ns se a referência ficar parada. A janela termina a 70% do período, acima do máximo de 54% previsto no comando. Nos controles a 40 ns comparamos a nova excitação e o relógio do elevador atrasado 5 ns. Para separar os eventos nos passos menores, a rampa primária começa 100 ps depois da origem de tempo, a janela 250 ps depois e o elevador 5,5 ns depois. Os períodos são preservados. As colunas `comparador` e `deslocamento_*_ps` em [picos.csv](resultados/picos.csv) permitem distinguir os casos.


A 40 ns, o comando ideal e os dois modelos de D6 produzem 76,45 e 96,49 V. Com o comando contínuo, os dois resultados passam para 75,70 e 97,80 V. Nos passos menores, mantivemos a excitação contínua. A comparação entre os passos de 40 e 20 ns nessa série envolve também a pequena mudança de fase descrita acima.

| Canal de 50 Ω, sem D11 | Dret inicial | Modelo ajustado ao PMEG | Ciclos acima de 100 V com o ajuste PMEG |
|---|---:|---:|---:|
| 40 ns e acionamento contínuo | 75,70 V em `ahs230` | 97,80 V em `aths230` | 0 de 130 |
| 20 ns e acionamento contínuo | 79,77 V em `ahf230` | — | — |
| 10 ns e acionamento contínuo | 81,53 V em `ah10` | 101,60 V em `ath10` | 15 de 130 |
| 5 ns e acionamento contínuo | 82,33 V em `ah5` | 101,39 V em `ath5` | 15 de 130 |

O modelo com porta e canal também pode atravessar os 100 V de comparação. Na última linha, a mediana dos 130 picos foi 81,50 V com Dret e 99,16 V com o ajuste PMEG. Para distinguir os cenários na placa, ainda faltam a identificação de D6, a conexão efetiva de D11 e os dados de acionamento de XQ1. A simulação ajuda a priorizar essas perguntas.

## 6 · Repetir e auditar os ensaios

Use o ngspice 42 e Python 3.11 no ambiente do projeto. Os [geradores das entradas](https://github.com/tarikdsm/Placa_potencia_DM/blob/placa-09/revisao09/simulacao/retorno/bancos.py) usam os circuitos da revisão e os ajustes de XQ1. Estes testes não exigem bibliotecas comerciais. A primeira execução completa pode levar bastante tempo.

```bash
./dm retorno
./dm retorno --conferir
./dm retorno --conferir --pacote
```

O primeiro comando só calcula casos sem resultado válido para a entrada atual. Use `./dm retorno --refazer` para repetir todos. O segundo exige os arquivos locais, confere a entrada de cada caso e recalcula tabelas e figuras. O último também monta `resultados/Retorno_UDR.zip` e relê todos os arquivos compactados para conferir as somas. No ZIP, os arquivos `.cir`, `.log` e `.raw` ficam juntos em `Retorno_UDR/ensaios/`. Para auditar os dados baixados sem repetir as simulações, copie esses três arquivos de cada caso para `.local/r09/retorno/` na revisão correspondente e use `./dm retorno --conferir`. Preserve a data dos arquivos ao extrair e copiar. O programa rejeita um resultado anterior à entrada local.

- Os 52 ensaios geraram 26.098.891 amostras no ambiente de referência. Há dois ensaios resistivos e 50 simulações da fonte. Em cada simulação integrada, a janela salva vai de 6 a 8 ms e cobre 130 ciclos de 65 kHz. Os [6.500 picos individuais](resultados/ciclos.csv) preservam o índice do ciclo, a contagem de amostras e o instante do máximo em relação ao relógio nominal. A linha indica o máximo amostrado, sem ajuste de uma parábola entre os pontos.
- A verificação confere o texto da entrada, o log, o cabeçalho, as variáveis, o tamanho do RAW binário, a ordem temporal, os valores finitos, o passo e a presença do comando em cada ciclo. Quando há dois subpassos com o mesmo instante representável, o leitor preserva os dois, aceita até 32 coincidências por série e exige diferença absoluta de até 0,001 em cada coluna. O intervalo de duração nula não acrescenta área à integral. No conjunto publicado, apenas `af230` e `aqf230` apresentam esses intervalos, dois em cada caso. O campo `coincidencias_RAW` permite localizá-los.
- As curvas de comparação usam interpolação linear na união dos tempos dos casos escolhidos e conservam cada pico de tensão. As contagens, médias, larguras e potências são calculadas diretamente nos arquivos brutos. O [resumo](resultados/resumo.json) inclui a assinatura das entradas, os parâmetros ajustados e os resíduos. O passo de cálculo e os pulsos ideais podem afetar a repetibilidade dos picos entre versões do simulador.
