# O que muda ao usar os modelos de U7 e PU1

[Dados brutos e circuitos dos 16 ensaios](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Ensaios_TI_UDR.zip) · [Resumo com extremos, tempos e identificadores](resultados/resumo.json) · [Estudo completo](https://github.com/tarikdsm/Placa_potencia_DM/tree/placa-09/revisao09/simulacao) · [Inspeção da placa](https://github.com/tarikdsm/Placa_potencia_DM/tree/placa-09/revisao09/inspecao)

**Dois circuitos diferentes reproduziram 22 V.** A média no conector foi 21,995 V com a amostragem antes de L7 e 22,005 V com a amostragem depois. Para isso, o resistor superior do divisor mudou de 11,06 para 10,70 kΩ. Uma leitura isolada de 22 V não determina onde o projetista captou a amostra. A ilha de R42 continua marcada como hipótese no CAD.

**O mínimo da saída de 54 V mudou menos de 3 mV entre dois modelos de controle.** Já a resposta após o mínimo foi diferente. Na simulação com os capacitores de saída inicialmente descarregados, o elevador chegou a 62,27 V antes de voltar para a vizinhança de 54 V. A resposta depende dos parâmetros escolhidos. Seria incorreto atribuir esse pico à placa real.

Todos os resultados abaixo são de simulação. Usamos dois macromodelos da Texas Instruments em bancos independentes. Os parâmetros externos, o acoplador óptico, o controle de U4 e os MOSFETs ainda são aproximações. Os ensaios não autorizam fabricação, testes na rede ou escolha de peças de reposição.

## 1 · A corrente na entrada de referência

A inscrição T4A3 em U7 é compatível com o [TL432AI em DBZ, dados elétricos e tabela de marcações da TI](https://www.ti.com/lit/ds/symlink/tl431.pdf#page=10). Nessa opção, REF é o terminal 1, cátodo o 2 e ânodo o 3. O TL431 em DBZ troca os dois primeiros. Para representar a função elétrica, usamos o [modelo TL431 da TI](https://www.ti.com/product/TL431#design-tools-simulation), chamado na ordem cátodo, ânodo, REF definida no arquivo de simulação.

O [banco de corrente contínua](https://github.com/tarikdsm/Placa_potencia_DM/blob/placa-09/revisao09/simulacao/fabricante/divisor.cir) varia a alimentação de 19 a 25 V em passos de 0,5 mV. Tomamos 1 mA no LED como um critério fixo de comparação. A razão dos resistores fixa a primeira aproximação

`V ≈ 2,495 × (1 + R42/R41) + Iref × R42`.

O macromodelo praticamente não carrega o divisor em CC, como verifica a lei de correntes no nó REF em todas as amostras. Injetamos a corrente de entrada como uma carga separada. Os extremos de 0 e 4 µA são ensaios de sensibilidade. Os 2 µA típicos e 4 µA máximos da ficha estão especificados sob condições próprias de ensaio, diferentes das da placa. A tolerância da referência e a do divisor não foram somadas.

| R41 / R42, em kΩ | LED a 1 mA com 0 µA | Com 2 µA | Com 4 µA |
|---|---:|---:|---:|
| 1,37 / 10,7 | 21,985 V | 22,007 V | 22,028 V |
| 19,1 / 147 | 21,701 V | 21,995 V | 22,289 V |
| 20 / 154 | 21,710 V | 22,018 V | 22,326 V |

Um divisor de maior resistência consome menos, porém a diferença entre os extremos da corrente em REF passa de 43 mV para até 616 mV. A [tabela completa](resultados/divisores.csv) inclui a tensão de cátodo, a corrente total por U7 e a tensão de saída de um receptor de teste. Os pares são exemplos calculados. As fotos não revelam esses valores.

## 2 · Em qual lado de L7 está o divisor?

![Divisores, tensão média por ciclo e ondulações antes e depois de L7](resultados/optica.png)

No [circuito com malha óptica](https://github.com/tarikdsm/Placa_potencia_DM/blob/placa-09/revisao09/simulacao/fabricante/optica.cir), o TL431 recebe as tensões relativas ao retorno secundário. Fontes controladas refletem as tensões e correntes do macromodelo sem ligar diretamente os retornos. R47 e XSM12 representam uma compensação possível. O LED de U8 aciona uma fonte de corrente com razão de transferência unitária e limitação por tensão. O sinal recebido em R23 reduz o comando de pico de U4 na proporção de 0,333 A/V, entre 0,24 e 1,78 A. Nada disso identifica a lei interna do controlador encontrado na placa.

Cada par usa o mesmo banco com rede senoidal de 127 V, 60 Hz, capacitores pré-carregados, R41 de 1,37 kΩ, corrente adicional de 2 µA e um aumento da carga de 54 V em 1,5 ms. Só muda a ligação conjunta de R42, R39 e R46. No caso `pre`, os três recebem o nó do fio branco de T1, `V22_BR`. No caso `pos` recebem `V22_F`. Os elementos entre o filtro final de 22 V e o conector estão agrupados. A tabela usa os passos adaptativos de 6 a 8 ms, com integração no tempo.

| Caso | R42 | Amostra | Média no conector | Ondulação em REF, pico a pico |
|---|---:|---|---:|---:|
| pre | 10,70 kΩ | antes de L7 | 21,340 V | 238,43 mV |
| pos | 10,70 kΩ | depois de L7 | 22,005 V | 0,68 mV |
| preb | 11,06 kΩ | antes de L7 | 21,995 V | 232,77 mV |
| posb | 11,06 kΩ | depois de L7 | 22,661 V | 0,67 mV |

A queda média em L7 e em sua resistência foi de cerca de 17 mV. A diferença de aproximadamente 0,66 V entre os resultados de cada par tem outra causa no modelo. Antes do filtro, os pulsos da retificação chegam ao divisor. A resposta não linear da malha faz com que os picos acionem o LED mesmo com média inferior à esperada. A interpretação depende do filtro, do ganho de U8 e da compensação. Para decidir entre as hipóteses seria mais útil ver o encontro das pistas de R42, R39 e R46 do que conhecer a tensão nominal.

[Comparação numérica](resultados/comparacao.csv) · [Médias por período de 65 kHz](resultados/ciclos.csv) · [Últimos 80 µs de REF, do fio branco e da saída](resultados/referencia.csv)

Com R42 de 11,06 kΩ, o primeiro ajuste de tolerância do ngspice interrompeu a integração. Os dois casos desse par usam `reltol=0.001` e os de 10,70 kΩ usam `0.0006`. O programa exige a série integral até 8 ms. Mantivemos a chave equivalente do estudo inicial em ambos os pares, para evitar trocar também as características de XQ1.

## 3 · Uma resposta com o LM5121

![Queda sob carga, rampa, comandos das chaves e sinal de corrente do LM5121](resultados/lm5121.png)

O [modelo de transiente do LM5121](https://www.ti.com/product/LM5121#design-tools-simulation) foi ligado pelos nomes dos sinais da declaração de subcircuito. Em cada ensaio uma fonte ideal de 22 V alimenta o elevador. A referência de 1,2 V e o divisor proposto de 220 kΩ + 220 kΩ sobre 10 kΩ dão `1,2 × (1 + 440/10) = 54 V`. As escolhas de 36 kΩ em RT e 75 kΩ em SLOPE seguem o método da [ficha da TI, pp. 15–16 e 33–34](https://www.ti.com/lit/ds/symlink/lm5121.pdf#page=15). As inscrições R060 motivaram usar 60 mΩ em cada um dos dois ramos do shunt. XL2 foi representado por 120 µH e 80 mΩ. As chaves PQ17 e PQ16 usam uma condutância que varia continuamente com a tensão de porta. PQ9 usa um MOSFET simplificado.

Em `lm_*.cir` os nomes locais R5, R6, R27 e R32 correspondem a PR5, PR6, PR27 e PR32. C17 é PC17, entre CSP e CSN. C18, C98, C37, C38 e Cres são PC18, PC98, PC37, PC38 e PC97. D15 e D16 são PD15 e PD16. Os elementos adicionais de compensação e polarização são hipóteses de teste. No circuito óptico completo, C17 volta a indicar o capacitor entre os dois retornos.

| Ensaio no ngspice 42 | Condições | Resultado |
|---|---|---|
| [Aumento de carga](resultados/lm_carga.csv) | Saída inicialmente em 54 V, SS de 22 nF, `FAST=1`. Aos 1,5 ms, entra um ramo de 270 Ω em paralelo com 180 Ω ao longo de 5 µs. A corrente nominal passa de 0,30 a 0,50 A. | Mínimo de **52,853 V** em 1,922 ms. Recuperação até 54,181 V em 3,147 ms. Média de 53,928 V nos 400 µs finais. |
| [Carga dos capacitores](resultados/lm_rampa.csv) | Saída inicialmente descarregada, SS de 18 nF, `FAST=0`, 180 Ω durante 6,5 ms. | Primeiro cruzamento por 54 V em 2,909 ms. Máximo de **62,271 V** em 3,661 ms. Média de 54,553 V nos 400 µs finais, ainda em acomodação. |

O circuito matemático integrado do filme chegou a **52,850 V** no mesmo degrau. A proximidade dos mínimos não comprova a dinâmica do circuito físico. Os dois modelos compartilham os mesmos capacitores, indutor e carga. No integrado a entrada do elevador também varia com o flyback.

Com carga aumentada, nos últimos 400 µs foram contados 98 ciclos completos de LO a 246,97 kHz. Nos cruzamentos de 2,2 V, o menor intervalo entre desligar uma chave e acionar a outra foi de 73,3 ns na ida e 76,2 ns na volta. A [janela de 12 µs](resultados/portas.csv) mostra as duas tensões porta–fonte e a corrente inferida do shunt. Esse critério numérico não mede condução simultânea na placa física.

Os ensaios do elevador partem com VCC e o capacitor de bootstrap carregados. É um teste parcial do elevador, sem partida do primário. As descontinuidades iniciais com `uic` podem produzir picos de corrente numéricos. Não use o primeiro ponto para estimar corrente de partida, dissipação ou dimensionamento.

## 4 · Troca dos transistores do elevador

![Médias de 10 µs, diferença em milivolts e comandos dos dois MOSFETs](resultados/h8.png)

O [ensaio lm_h8](resultados/lm_h8.csv) repete o aumento de carga e conserva a rede de controle do LM5121. Só mudam os modelos das três chaves. A menor tensão passa de 52,8525 para **52,8511 V**. A diferença entre os mínimos é de 1,46 mV. As [médias de 10 µs](resultados/comparar_h8.csv) afastam-se em até 1,69 mV. Diferenças dessa ordem dependem inclusive das tolerâncias numéricas e da fase de comutação.

| Grandeza simulada | Base | Hipótese H8 |
|---|---:|---:|
| Instante do mínimo após a mudança de carga, contado desde o início | 1,922 ms | 1,926 ms |
| Tensão média nos últimos 400 µs | 53,9278 V | 53,9277 V |
| Frequência nos 98 períodos finais completos | 246,973 kHz | 246,965 kHz |
| Menor pausa de LO para HO a 2,2 V | 73,30 ns | 72,74 ns |
| Menor pausa de HO para LO a 2,2 V | 76,23 ns | 78,63 ns |

Nas [curvas das portas](resultados/portas_h8.csv), cada caso usa como origem a última descida de LO por 2,2 V que ainda permite observar os 220 ns seguintes. A queda de LO fica mais lenta e a porta de PQ16 apresenta um pequeno pulso negativo. O alinhamento relativo permite comparar as bordas mesmo com pequenas diferenças de frequência. Os tempos absolutos constam em `referencia_s` no resumo.

### Como foram aproximadas as três peças

As inscrições e as abas de dreno foram comparadas nas [fotos M07 a M09](https://github.com/tarikdsm/Placa_potencia_DM/tree/placa-09/revisao09#quais-são-os-três-mosfets-do-elevador). Para testar um ponto de operação, decompusemos os valores de pequeno sinal a 1 MHz. Usamos `Cgs = Ciss − Crss`, `Cgd = Crss` e `Cds = Coss − Crss`. O capacitor de junção que já existia no diodo de corpo de PQ16 e PQ17 foi retirado para evitar contagem dupla.

| Referência de comparação | Ciss / Coss / Crss | Cgs / Cgd / Cds no circuito |
|---|---|---|
| PQ9 · [Kingwell KWD011N10RH8, p. 3](https://www.kingwell-tw.com.tw/fileauth.php?file=upload%2Fcategory%2F174643709952.pdf&filename=KWD011N10RH8_DFN5x6_KW.pdf#page=3) | 2.841 / 313 / 33 pF a 25 V | 2.808 / 33 / 280 pF |
| PQ16 e PQ17 · [CYStek MTB030N10RH8, p. 3](https://ftp01.cystekec.com/MTB030N10RH8.pdf#page=3) | 1.100 / 110 / 25 pF a 50 V | 1.075 / 25 / 85 pF por peça |

Para PQ9 usamos um canal de nível 1 com limiar de 2 V, `Kp = 76,39 A/V²` e 3,78 mΩ em cada terminal de potência. A aproximação `Rs + Rd + 1 / [Kp × (Vgs − Vto)]` dá 9,20 e 12,80 mΩ a 10 e 4,5 V de porta. Para as chaves síncronas adotamos 30 mΩ entre os valores típicos de 26 e 34 mΩ, mantendo a transição suave do ensaio base. A capacitância real depende da tensão. O ensaio investiga sensibilidade do controle, sem determinar perdas, aquecimento ou a identificação dos fabricantes.

## Como conferir os resultados

O ZIP inclui as 16 entradas `.cir`, as saídas binárias `.raw` do ngspice, os registros `.log`, os resumos, os gráficos e um manifesto SHA-256. Para ler dados prontos bastam os CSV ou um leitor de RAW do ngspice. Os CSV de exibição têm menos amostras que os dados originais. O [resumo](resultados/resumo.json) usa as **9.248.282 amostras originais** e interpolação nas fronteiras das janelas. A verificação rejeita registros interrompidos, colunas e tamanhos inconsistentes, tempos não crescentes, amostras não finitas e intervalos incompletos.

Para recalcular na raiz do repositório, use Linux com Python 3.11, NumPy 2, Matplotlib, curl e ngspice 42. Os modelos da TI ficam apenas na instalação local. O comando de instalação obtém [SLVM071](https://www.ti.com/lit/zip/SLVM071) e [SNVM962](https://www.ti.com/lit/zip/SNVM962), verifica os hashes dos pacotes e das bibliotecas e executa as séries que faltam.

```bash
./dm fabricante --instalar
./dm fabricante --conferir --pacote
./dm fabricante --refazer
```

Para executar um caso avulso, copie a entrada para a pasta de trabalho `.local/r09/fabricante/`, onde estão `TL431.lib`, `LM5121.lib` e o arquivo `.spiceinit` com `set ngbehavior=ps`. Por exemplo, nessa pasta use `ngspice -b -r novo.raw -o novo.log lm_carga.cir`. Preserve os nomes originais para o verificador do projeto. A [implementação](https://github.com/tarikdsm/Placa_potencia_DM/tree/placa-09/revisao09/simulacao/fabricante) contém os identificadores esperados em `modelos.py` e os cálculos em `ensaiar.py`.
