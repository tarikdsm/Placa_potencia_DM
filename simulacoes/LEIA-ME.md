# Simulações da fonte do Dream Router

[Abrir o laboratório virtual](laboratorio.html) · [Consultar o mapa da placa](../index.html) · [Ver o esquema parcial](../esquema/Fonte_DM.pdf)

Os quatro ensaios ajudam a entender como a fonte poderia produzir as duas tensões indicadas nos conectores. **Os resultados abaixo vieram do LTspice. Não houve medição elétrica na placa.** A hipótese de que os 22 V alimentem o conversor de 54 V continua em aberto. Use estes modelos apenas para estudo virtual. Eles não validam a ligação dos chicotes, a segurança do isolamento ou alterações no equipamento.

## Qual ensaio abrir

| Pergunta | Circuito | O que o modelo representa |
|---|---|---|
| Por que a tensão cai entre os picos da rede? | A · [entrada.cir](entrada.cir) | Ponte completa, capacitor e carga resistiva |
| Como 22 V podem se tornar quase 54 V? | B · [elevador.cir](elevador.cir) | Conversor elevador com uma chave e um diodo |
| O que muda com duas chaves alternadas? | C · [sincrono.cir](sincrono.cir) | Elevador síncrono com chave de desconexão e resistores de medição |
| Como um estágio afeta o seguinte? | D · [conjunto.cir](conjunto.cir) | Ponte, flyback com controle matemático e elevador com diodo |

## Experimentos no navegador

Abra [laboratorio.html](laboratorio.html) mantendo [variacoes.js](variacoes.js) na mesma pasta. O navegador lê 13 simulações pré-calculadas e funciona sem servidor. A linha turquesa mostra a seleção. Ao mudar o controle, a linha amarela tracejada mostra a referência para comparação.

1. **Retificador.** Mova o controle de capacitância entre 33, 47, 68, 101 e 150 µF. Compare os vales da tensão no capacitor. De 33 para 68 µF, a ondulação cai de 27,65 para 14,92 V pico a pico. A [foto 13](../fotos/originais/13.jpg) mostra XC1 de 68 µF / 400 V. O proprietário identificou XC2 como CapXon de 33 µF / 400 V. A opção de 101 µF representa a soma hipotética dos dois em paralelo. As fotos não confirmam essa ligação.
2. **Elevador com diodo.** O ciclo de trabalho, ou *duty*, é a fração do período em que a chave inferior fica ligada. Compare 50%, 55%, 59,26% e 62%. A 55%, a tensão média fica em 48,28 V. A 62%, sobe para 57,19 V. O modelo mantém o ciclo escolhido mesmo quando a saída passa de 54 V.
3. **Elevador síncrono.** Alterne entre os dois elevadores sem mudar o ciclo de trabalho. A 59,26%, a saída do síncrono fica cerca de 0,30 V acima da saída com diodo. Também mudam as perdas e os elementos de entrada. Essa diferença, sozinha, não determina a eficiência.

Nos elevadores, **o gráfico mostra corrente em ampères e os indicadores mostram tensão**. A curva cobre os quatro últimos ciclos de comutação, de 31,984 a 32 ms. A média e a ondulação usam todo o último milissegundo. No retificador, gráfico e indicadores cobrem de 150 a 200 ms. O quadro **As etapas juntas** mostra o ensaio D com parâmetros fixos e independe dos controles.

## Resultados dos circuitos de referência

Valores arredondados das diretivas `.meas` nos arquivos `.log` do LTspice 26.2.1 para Windows, a 27 °C. A ondulação pico a pico é a diferença entre máximo e mínimo na janela indicada.

| Registro e sinal | Janela | Tensão média | Ondulação pico a pico | Outra medida |
|---|---|---:|---:|---|
| A · `entrada.log` · `V(bus)` | 150–200 ms | 146,235 V | 14,922 V | Pico de 153,517 V |
| B · `elevador.log` · `V(saida)` | 31–32 ms | 53,342 V | 32,307 mV | `I(Lmag)` de 0,5110 a 0,9438 A |
| C · `sincrono.log` · `V(saida)` | 31–32 ms | 53,643 V | 32,528 mV | `I(Lmag)` de 0,5156 a 0,9476 A |
| D · `conjunto.log` · `V(bus)` | 25–50 ms | 144,307 V | — | Barramento do primário |
| D · `conjunto.log` · `V(saida22)` | 25–50 ms | 22,044 V | 179,550 mV | 11,044 W na carga de 44 Ω |
| D · `conjunto.log` · `V(saida54)` | 25–50 ms | 53,378 V | 42,961 mV | 15,829 W na carga de 180 Ω |

Em C, a medida `sobreposicao` retornou zero para o máximo do produto dos dois comandos. Isso vale para os pulsos ideais da simulação. Em D, cada potência é a média de `V²/R` no respectivo resistor. Os 11,044 W da carga de 22 V excluem a potência que esse estágio também fornece ao elevador. As cargas foram escolhidas para o estudo e não estabelecem a potência nominal da fonte.

## Hipóteses e limites

### A · Entrada retificada

A senoide de 110 V eficazes a 60 Hz alimenta uma ponte de quatro diodos genéricos por uma resistência de 2 Ω. Cada diodo usa queda de 0,75 V e resistência de condução de 50 mΩ. O barramento contém apenas 68 µF e uma carga de 1 kΩ. Entre as recargas, o capacitor fornece corrente ao resistor. O circuito omite o filtro de interferência, o segundo eletrolítico e o consumo pulsante do flyback. Em D, o flyback substitui a carga de 1 kΩ, o que ajuda a explicar a outra tensão média do barramento.

### B e C · Duas formas de elevar a tensão

Em condução contínua, sem perdas, a aproximação `Vout = Vin / (1 − D)` dá `D = 1 − 22/54 ≈ 0,592593`. Essa é a origem da referência de 59,26%. A [nota de aplicação da Texas Instruments sobre conversores elevadores](https://www.ti.com/lit/an/slva372d/slva372d.pdf) discute o cálculo do estágio e o efeito das perdas.

Ambos os ensaios fixam a entrada em 22 V, a comutação em 250 kHz e a carga em 180 Ω. O indutor de 120 µH com 80 mΩ parte de 0,72 A. A leitura de 120 µH para a marcação `121` é uma hipótese. Os dois capacitores de 18 µF estão em paralelo no modelo, cada um com 50 mΩ em série e tensão inicial de 54 V. Os ensaios começam pré-carregados, sem regulação da saída.

- **B** emprega uma chave de 30 mΩ e um diodo com queda de 0,45 V e resistência de 30 mΩ.
- **C** troca o diodo principal por uma chave síncrona. Os comandos deixam 50 ns de intervalo entre conduções e há diodos de corpo simplificados. A chave de desconexão permanece ligada. Os dois resistores de 60 mΩ em paralelo equivalem a 30 mΩ. A [foto 16](../fotos/originais/16.jpg) identifica PU1 como LM5121. O ensaio reproduz a disposição geral da [aplicação da Texas Instruments](https://www.ti.com/lit/ds/symlink/lm5121.pdf), sem reproduzir o controle de corrente, a partida ou as proteções internas do CI.

### D · Cadeia completa idealizada

O modelo inicia a rede de 110 V eficazes no pico da senoide. Os capacitores de 68 µF, 660 µF e 36 µF começam em 150 V, 22 V e 54 V, respectivamente. Esse ponto de partida permite observar a transferência de energia sem simular a partida a frio.

- **Transformador.** O flyback opera a 100 kHz. Foram atribuídos 350 µH ao primário, relação de espiras de 4,5 para 1 e cerca de 17,28 µH ao secundário, obtidos por `350 / 4,5²`. O acoplamento `K1 = 1` elimina a indutância de dispersão. As resistências dos enrolamentos são 0,35 Ω e 0,03 Ω. Esses dados de T1 são hipotéticos. A [Analog Devices explica o modelo de indutores acoplados](https://www.analog.com/en/resources/technical-articles/2017/09/14/04/06/ltspice-basic-steps-for-simulating-transformers.html) e a [Texas Instruments descreve o funcionamento do flyback](https://www.ti.com/document-viewer/lit/html/SSZTCW6).
- **Realimentação fictícia.** A fonte comportamental `Bprim` lê diretamente o erro entre 22 V e a saída secundária e ajusta a largura dos pulsos conforme a tensão do barramento. Usa os coeficientes arbitrários 1,27 e 0,4, limita o denominador a pelo menos 80 V e restringe o ciclo de trabalho a 3%–41,5%. Uma rampa determina os instantes de comutação. Essa equação substitui o comportamento desconhecido de U4 e U8. O resistor de 1 GΩ no retorno secundário fornece apenas uma referência numérica ao simulador.
- **Saídas.** O secundário alimenta a carga de 44 Ω e o elevador de 250 kHz. Esse elevador usa um diodo de 0,5 V, indutor de 120 µH, ciclo fixo de 59,26% e carga de 180 Ω. Por isso, o ensaio D se aproxima de B no estágio final. A comparação com C requer considerar a retificação síncrona e a diferença entre uma entrada fixa e a tensão produzida pelo flyback.

## Repetir os ensaios

No Linux com as [ferramentas locais](../README.md#atalhos-no-linux), execute `./dm ensaios` na raiz para rodar os quatro modelos. Use `./dm variacoes` para incluir os 13 cenários. Para abrir apenas o modelo integrado no LTspice, use `./dm simular`.

No Windows, na raiz do projeto, execute no PowerShell um dos comandos abaixo com o LTspice instalado. O primeiro roda os quatro modelos básicos. O segundo inclui a atualização dos 13 cenários do laboratório.

```powershell
.\simulacoes\executar.ps1
.\simulacoes\executar.ps1 -Variacoes
```

Para inspecionar um circuito isolado, abra o arquivo `.cir` no LTspice e execute a simulação. O arquivo `.log` registra as medidas, o `.raw` contém as formas de onda e o `.plt` guarda a configuração dos gráficos. Os resultados desta página correspondem aos arquivos de referência. Faça uma cópia antes de mudar os parâmetros.

O script [variacoes.py](variacoes.py) usa Python com NumPy e spicelib. Ele simula cópias temporárias dos modelos A, B e C e atualiza [variacoes.csv](variacoes.csv) e [variacoes.js](variacoes.js). Os mínimos e máximos da tabela vêm de 401 pontos interpolados da curva exibida. Eles podem diferir dos extremos calculados diretamente pelo LTspice. O script [curvas.py](curvas.py) prepara separadamente os trechos dos ensaios A e C usados no vídeo.

### Exemplo independente de meia onda

Os desenhos [meia-onda.asc](exemplo/meia-onda.asc) e [teste470u.asc](exemplo/teste470u.asc) usam uma senoide de **6 V de pico** a 60 Hz, um diodo 1N4007 e uma carga de 680 Ω. O primeiro usa 100 µF e o segundo, 470 µF. Esse exercício introdutório fica fora dos quatro modelos e da tabela do laboratório.
