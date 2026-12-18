# O que sustenta cada capítulo

**Por que quatro espiras bastam para duas tensões?** No circuito proposto, o secundário de potência de T1 alimenta um primeiro barramento próximo de 22 V. A partir dele, um ramo segue ao conector e outro alimenta um conversor elevador. O segundo estágio explica os 54 V. O LM5121, o indutor e os MOSFETs são as pistas que ligam a fotografia à hipótese.

A placa traz **11-03259-07** na serigrafia. O código **113-03259-12** que aparece na miniatura é o da etiqueta da montagem. A base elétrica, as redes propostas e o CAD são os da [revisão 09](../revisao09/README.md). Da revisão 10 usamos [fotogrametria, medidas e nuvem da frente](../revisao10/fotogrametria/README.md). A [fonte de dados](../revisao09/dados/placa.txt) distingue ilhas e trilhas aparentes (`+`), inferências (`~`), propostas (`?`) e terminais sem atribuição (`-`). O traçado automático e a concordância entre simuladores não comprovam continuidade sob a resina.

Clique nos horários para abrir os capítulos correspondentes no [YouTube](https://www.youtube.com/watch?v=kKs-EwNNY8I).

## Evidência física e construção

| Tempo | O que aparece | Base e limite da interpretação |
|---|---|---|
| [00:00](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=0s) | Duas saídas e uma câmera infravermelha | As identificações de tensão estão na [placa](../fotos/originais/01.jpg). A [ficha do UDR](https://techspecs.ui.com/unifi/cloud-gateways/udr) e o [documento da Ubiquiti](https://dl.ui.com/ds/udr_ds.pdf) especificam fonte interna de 50 W, entrada de 100 a 240 V, 50/60 Hz e duas portas com PoE. A câmera ilustra uma mudança de consumo. |
| [01:02](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=62s) | Paralaxe e escala | [Oito fotos e 59 quadros](../revisao10/fotogrametria/README.md) deram origem a [1.241.911 pontos](../revisao10/3d/Frente_UDR.ply). A placa de 100 × 75 mm é a referência adotada. A altura estimada de C23 é 14,30 mm, sensível à escala, aos reflexos e à seleção de vistas. |
| [02:08](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=128s) | Laminado, cobre, máscara, via em corte, pasta, fusão, pinos e cola | As fotos mostram ilhas, soldas e componentes. O desenho da via e a montagem SMD ilustram processos comuns. A ordem de produção, as camadas internas e o perfil térmico da fábrica são desconhecidos. O [inventário](../revisao09/README.md#o-que-está-desenhado) tem 119 posições e 106 componentes montados. |
| [03:13](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=193s) | Fusível, possível varistor e filtro | As [micrografias e leituras](../revisao09/README.md#capacitores-cinza-e-chave-colada-a-t1) dão 0,33 µF e 0,1 µF. Para o princípio dos fluxos, veja a [nota da Coilcraft sobre choque de modo comum](https://www.coilcraft.com/en-us/other/common-mode-choke-design/). A identificação do disco amarelo é parcial. |
| [04:34](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=274s) | Ponte e reserva de energia | A disposição das pistas sugere a ponte. O capacitor de 68 µF é [legível](../fotos/originais/13.jpg) e o de 33 µF foi informado pelo proprietário. A ligação em paralelo é uma hipótese. Em 127 V e 30 W, a [simulação de entrada](../revisao09/simulacao/README.md) reduz a ondulação de aproximadamente 18 para 12,22 V. Com 101 µF e 177 V, ½CV² dá 1,58 J. |

## Chaveamento e isolamento

| Tempo | O que aparece | Base e limite da interpretação |
|---|---|---|
| [06:00](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=360s) | Partida, rampa de corrente e transferência de energia | O [modelo de XQ1](../revisao09/simulacao/microscopia/README.md) é compatível com parte da marcação e a aba visível. O primário adota regulação matemática e 65 kHz. A peça e a frequência efetivas seguem em aberto. A [análise de flyback da TI](https://www.ti.com/lit/an/slva589/slva589.pdf) explica a sequência de condução. |
| [07:25](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=445s) | Transformador ATQ27-455 aberto | A inscrição, os pinos e as saídas são compatíveis com a [ficha da Semitel, pp. 3, 4 e 7](https://www.semitelint.com/download_detail_74e1jUltPYLMrhzK6ECpi3re4poKWQueoWqFWS6Z4BA#page=3). A reconstrução segue 16 + 15 espiras no primário, quatro no secundário de potência e três no auxiliar. A relação 31/4 = 7,75 vale para as tensões induzidas. Os 100 kHz da ficha são condição de ensaio de indutância. |
| [09:03](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=543s) | Branco, preto e amarelo | O proprietário confirmou as soldas. A derivação da blindagem para o amarelo, a orientação do secundário e D6 no retorno são interpretações. O [fio preto](../revisao09/simulacao/retorno/README.md) varia em relação ao retorno secundário. Na [simulação a 127 V](../revisao09/simulacao/README.md) sua mediana chega a +42,8 V durante o comando ativo. |
| [10:22](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=622s) | Dispersão e grampo | A média de cinco amostras da ficha é 3,34 µH e o limite é 25 µH. O [modelo simples](../revisao09/simulacao/README.md) prevê cerca de 436 e 656 V. Com capacitância variável, o [outro modelo](../revisao09/simulacao/microscopia/README.md) chega perto de 695 V. Esses números não estabelecem a margem de segurança da placa. |
| [11:36](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=696s) | D6, D11 e resolução temporal | A [distância estimada nas imagens](../revisao09/analise/diodos.csv) impede identificar D6 só pelo código. Nos [ensaios sem D11](../revisao09/simulacao/retorno/README.md), passo e tolerância alteram o pico calculado de 89,85 para 114,43 V. O supressor é hipotético. |
| [12:47](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=767s) | Realimentação óptica | U7 é tratado como referência da [família TL431](https://www.ti.com/lit/ds/symlink/tl431.pdf). O [estudo das duas amostragens](../revisao09/simulacao/fabricante/README.md) compara a ondulação antes e depois de L7. O modelo interno do optoacoplador é ilustrativo. A classe de segurança do capacitor azul está ilegível. |

### Conferência de T1

A cópia consultada da especificação **ATQ27-455, versão I, 6 de janeiro de 2021**, tem sete páginas e SHA-256 `e829c1e6323f7ca500bff358064ece06705eb3512b28217896018f91749f303c`. Na página 3, a tabela de espiras dá as sequências 3–4, A–B, 4–5 e 2–1. A nota do desenho indica o corte de dois terços do pino 4. A página 4 indica 700 µH ± 10% para o primário e até 25 µH para a dispersão sob as condições de ensaio. A página 7 registra 3,31, 3,35, 3,34, 3,35 e 3,36 µH em cinco amostras. A média aritmética de 3,342 µH arredonda para 3,34 µH. Esses dados descrevem as peças da ficha. Não houve abertura nem medição interna de T1 da placa fotografada.

## De 22 V a 54 V

| Tempo | O que aparece | Base e limite da interpretação |
|---|---|---|
| [14:02](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=842s) | O controlador e os três MOSFETs | A leitura LM5121 remete ao [controlador de elevador síncrono da TI](https://www.ti.com/lit/ds/symlink/lm5121.pdf). As funções dos [três transistores](../revisao09/README.md#quais-são-os-três-mosfets-do-elevador) são propostas. A identificação de dispositivos PoE pertence ao circuito das portas. |
| [15:22](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=922s) | Tempo morto, capacitor flutuante e balanço volt-segundo | No caso ideal em condução contínua, D = 1 − 22/54 ≈ 59,26%. A 250 kHz e com 120 µH supostos para a marca 121, ΔI = 22D/(Lf) ≈ 0,435 A. Compare a [equação de projeto](https://www.ti.com/lit/an/slva372d/slva372d.pdf) com os [dados simulados](../revisao09/simulacao/resultados/elevador.csv). |
| [16:38](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=998s) | Dois resistores de 60 mΩ | O paralelo dá 30 mΩ. Os 75 mV típicos do [LM5121, p. 7](https://www.ti.com/lit/ds/symlink/lm5121.pdf#page=7) correspondem a cerca de 2,5 A de pico no indutor. A carga de 27 W é um exemplo agregado. O [limite por porta do UDR](https://techspecs.ui.com/unifi/cloud-gateways/udr) é 15,4 W. |
| [17:42](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=1062s) | Qual saída cai? | O [degrau de carga](../revisao09/simulacao/resultados/degrau_nominal.csv) acrescenta 270 Ω em paralelo com 180 Ω aos 1,5 ms. As duas tensões caem. Os [dois simuladores](../revisao09/simulacao/README.md) dão mínimos de 52,8503 e 52,8496 V no ramo elevado. O [modelo do fabricante](../revisao09/simulacao/fabricante/README.md) fixa a entrada e muda a dinâmica. O pico acima de 62 V vem de outro ensaio, com saída inicialmente descarregada. |
| [19:06](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=1146s) | Recapitulação e dúvida sobre U4 | A [lista de terminais](../revisao09/dados/pinos.csv) deixa 13 sem atribuição. Os pinos 4, 9 e 10 de [U4](../revisao09/inspecao/guia_U4.png) continuam em aberto. Uma ficha compatível com a marcação e o encapsulamento pode ajudar a testar a hipótese. |

### Como conferir os mínimos da última cena de simulação

O [gráfico de 8 ms](../revisao09/simulacao/resultados/degrau_nominal.csv) foi reamostrado em 2.001 pontos. Cada ponto corresponde a 4 µs. Os cursores e as comparações entre simuladores usam os extremos do [resultado em passo adaptativo](../revisao09/simulacao/resultados/resumo.json), em `chaveamento.nominal`. É por isso que procurar apenas o menor valor do CSV dá cerca de 52,854 V, alguns milivolts acima do mínimo calculado.

| Saída | Mínimo após o degrau | Instante desde o início | Média nos últimos 2 ms |
|---|---:|---:|---:|
| 54 V | 52,8503 V | 1,9466 ms | 53,9682 V |
| 22 V | 21,6328 V | 2,7441 ms | 21,9605 V |

A queda no ramo de 22 V atinge o mínimo cerca de 0,80 ms depois da queda no ramo de 54 V. As casas decimais permitem conferir a simulação. A precisão da placa real é desconhecida.

**Segurança.** A demonstração é virtual. A rede oferece risco de choque e há [energia armazenada em capacitores](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333) mesmo após desligar. Não toque nos terminais, não energize a placa e não use esta reconstrução como projeto de fabricação ou reparo.
