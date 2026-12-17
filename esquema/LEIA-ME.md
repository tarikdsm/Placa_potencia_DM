# Fonte interna do Dream Router (UDR)

Abra `Fonte_DM.kicad_pro` no KiCad 10 e, em seguida, `Fonte_DM.kicad_sch`. Para consultar o desenho sem o editor, use `Fonte_DM.pdf` em formato A3. Os símbolos estão incorporados ao esquema. Para editar a biblioteca local, mantenha `Levantamento.kicad_sym` e `sym-lib-table` na mesma pasta.

## Como ler o desenho

- As linhas verdes representam associações locais inferidas pela aparência das trilhas e ilhas de cobre nas fotografias. Não houve teste de continuidade. Faltam dados sobre vias, camadas e trechos encobertos.
- As linhas laranja tracejadas são hipóteses gráficas. Elas ficam fora da lista elétrica de conexões. Os blocos de controle, isolamento e potência cuja pinagem física permanece desconhecida aparecem como símbolos funcionais.
- A propriedade **Evidência** de cada símbolo identifica a origem da leitura. A letra X no início de uma referência indica um nome atribuído no levantamento. A marcação C23 também admite a leitura CX3.
- Os terminais de J1 têm nomes locais A e B. Os rótulos de 22 V e 54 V nos chicotes seguem a serigrafia. A numeração no esquema não determina a ordem física, a polaridade ou a função de cada fio.

O arquivo `redes_locais.csv` reúne as 17 redes com pelo menos dois terminais exportadas do esquema. Por exemplo, `R37.1` designa o terminal 1 do símbolo R37. Os grupos podem se juntar a outras redes por trajetos ocultos.

## Revisão 08 · Fios de T1

O proprietário confirmou as três soldas do ATQ27 / 455 / 2223 M. Na orientação da [foto 3](../fotos/originais/03.jpg), o fio dourado (amarelo) sai pela parte inferior e termina em [T1_YELLOW](../index.html#T1_YELLOW), visível na [foto 20](../fotos/originais/20.jpg). Na parte superior saem o branco para [T1_WHITE](../index.html#T1_WHITE) e o preto para [T1_BLACK](../index.html#T1_BLACK). A [foto 22](../fotos/originais/22.jpg) mostra essas duas inscrições no verso.

O bloco 03 registra as correspondências físicas. Continuam em aberto os pares de terminais de cada enrolamento, a fase, a relação de espiras e os destinos das trilhas. O símbolo de T1 permanece funcional e a lista de redes locais não mudou.

## Revisão 07 · Microscopia

As [14 micrografias do mapa](../index.html#microscopia) esclarecem as inscrições nos componentes. A [revisão 09](../revisao09/README.md#capacitores-cinza-e-chave-colada-a-t1) incorpora M11 a M14 nos dois primeiros circuitos. Os links M01 a M10 abaixo abrem os originais na ordem de captura. A revisão mantém os 53 símbolos e as 17 redes locais da revisão 06. As funções desenhadas em laranja ainda dependem da identificação das trilhas.

| Imagem | Posição | Leitura | Interpretação |
| --- | --- | --- | --- |
| [M01](../fotos/originais/Dino-lite/Placa_2026-12-17_12-16-28_175404.png) | U4 | `uP9307PSAA / DFCG000.01 / 2210` | CI de dez terminais no primário. A pinagem continua em aberto. |
| [M02](../fotos/originais/Dino-lite/Placa_2026-12-17_12-17-00_369806.png) | U8 | `M19 / 1008 • X` | A marcação e a posição na barreira de isolamento favorecem o optoacoplador [Lite-On LTV-1008, p. 3](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/lite-on/6E/1F/LTV-10XX-G_series__Rev.K.pdf#page=3). A variante exata continua em aberto. |
| [M03](../fotos/originais/Dino-lite/Placa_2026-12-17_12-17-19_354181.png) | D6 | `10T100` | A [foto 22](../fotos/originais/22.jpg) situa a peça junto de T1_BLACK e D11. O bloco de retificação é uma hipótese. |
| [M04](../fotos/originais/Dino-lite/Placa_2026-12-17_12-17-30_346833.png) | D11 | `DX` | O emblema coincide com o de D6. O fabricante e os modelos dos dois diodos continuam em aberto. D11 consta na anotação do bloco 03. |
| [M05](../fotos/originais/Dino-lite/Placa_2026-12-17_12-17-46_410970.png) | PU1 | `LM5121 / MH` | Confirma a leitura da foto 16 e a identificação do [controlador elevador síncrono da TI](https://www.ti.com/lit/ds/symlink/lm5121.pdf#page=3). |
| [M06](../fotos/originais/Dino-lite/Placa_2026-12-17_12-18-24_223600.png) | U7 | `T4A3` | Forte correspondência com TL432AI. Tanto a [TI, p. 44](https://www.ti.com/lit/ds/symlink/tl431.pdf#page=44) como a [HGSEMI, p. 3](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/hgsemi/3F/68/TL431ACZ.pdf#page=3) usam essa marca em SOT-23 de três terminais. |
| [M07](../fotos/originais/Dino-lite/Placa_2026-12-17_12-18-40_964205.png) | PQ17 | `B030 / N10R / 1G01` | A mesma peça aparece à esquerda em M08. |
| [M08](../fotos/originais/Dino-lite/Placa_2026-12-17_12-18-46_072064.png) | PQ17 e PQ16 | `B030 / N10R` | PQ17 à esquerda e PQ16 à direita, por comparação com a [foto 5](../fotos/originais/05.jpg) girada 90° no sentido anti-horário. A última linha de PQ16 está parcialmente encoberta. |
| [M09](../fotos/originais/Dino-lite/Placa_2026-12-17_12-18-57_543064.png) | PQ9 | `D011 / N10R / 1L01` | A própria referência PQ9 aparece ao lado do encapsulamento. O código difere do par PQ16 e PQ17. |
| [M10](../fotos/originais/Dino-lite/Placa_2026-12-17_12-19-16_773186.png) | XF1 | `392 / T2A 250V` | Fusível de ação retardada de 2 A, 250 V, na entrada da fonte. |

### Como U7 e U8 podem regular a saída

Na hipótese desenhada, U7 compara uma fração da tensão de saída com a referência interna e varia a corrente no LED de U8. O fototransistor de U8 transmitiria o erro ao primário. A imagem M06 mostra também passivos próximos a U7. Não é possível deduzir os valores do divisor ou a tensão regulada pela cor dos componentes.

Na [tabela 5-1 da TI](https://www.ti.com/lit/ds/symlink/tl431.pdf#page=4), o TL432 em DBZ usa 1 para referência, 2 para cátodo e 3 para ânodo. No TL431 em DBZ os pinos 1 e 2 trocam de função. Essa diferença impede presumir a troca direta entre os modelos. O esquema conserva os blocos sem atribuir conexões físicas.

### O que as marcações dos MOSFETs permitem concluir

PQ16 e PQ17 são compatíveis com o [CYStek MTB030N10RH8, p. 10](https://ftp01.cystekec.com/MTB030N10RH8.pdf#page=10). Para PQ9, a mesma gravação aparece nas fichas do [CYStek MTD011N10RH8, p. 10](https://www.alldatasheet.net/html-pdf/818703/CYSTEKEC/MTD011N10RH8/3944/10/MTD011N10RH8.html) e do [Kingwell KWD011N10RH8, p. 9](https://www.kingwell-tw.com.tw/fileauth.php?file=upload%2Fcategory%2F174643709952.pdf&filename=KWD011N10RH8_DFN5x6_KW.pdf#page=9). A foto não distingue os fabricantes.

Os candidatos são MOSFETs de canal N em DFN de 5 × 6 mm. Os 100 V indicam o limite entre dreno e fonte do componente. A 25 °C e com 10 V entre porta e fonte, a resistência máxima em condução é de [34 mΩ a 6 A para o B030](https://ftp01.cystekec.com/MTB030N10RH8.pdf#page=3) e [12 mΩ a 11,5 A para o D011](https://www.alldatasheet.net/html-pdf/818703/CYSTEKEC/MTD011N10RH8/1179/3/MTD011N10RH8.html). A semelhança física não estabelece equivalência elétrica.

As fichas indicam fonte nos terminais 1 a 3, porta no 4 e dreno nos terminais 5 a 8. As fotos não permitem seguir os comandos DG, HO e LO de PU1 até as portas. Os três MOSFETs permanecem como blocos funcionais sem pinos conectados.

## Revisão 06

O detalhe 06 acompanha as [fotos 21](../fotos/originais/21.jpg), [22](../fotos/originais/22.jpg) e [23](../fotos/originais/23.jpg) na orientação original. Os círculos representam soldas observadas. Os índices são nomes locais, sem correspondência estabelecida com a pinagem de catálogo. Os blocos D representam diodos de polaridade ainda indeterminada.

| Referência local | Interpretação visual |
| --- | --- |
| XS2 | Segunda solda da esquerda para a direita na fileira de quatro abaixo da gota azul na foto 22. A trilha oblíqua chega ao lado direito de D9 (A7), designado D9.1. |
| XS3 | Terceira solda da mesma fileira. Uma faixa de cobre segue até o terminal superior de D10 (D10.1). O terminal inferior parece compartilhar cobre com as ilhas inferiores de C2, R37 e R38. |
| XS4 | Quarta solda da fileira. Parece compartilhar cobre com as ilhas superiores de C2, R37 e R38. A relação dessa área com C31, C36 e C35 permanece em aberto. |
| XBA1 | Solda central superior do grupo de quatro de XBR1 na foto 23. A trilha fina chega à ilha direita da posição vazia D2. |
| XBA2 | Solda central inferior do mesmo grupo. A trilha chega ao terminal direito de D1 (A7). A ilha esquerda de D1, a ilha esquerda de D2 e o lado direito de R4 (2002, 20 kΩ) parecem compartilhar cobre. |

As soldas XS2 a XS4 ficam **fora** da gota azul. A foto não revela a pinagem de XQ1. O símbolo riscado D2 identifica ilhas sem componente montado e, portanto, sem ligação interna entre elas. A [foto 18](../fotos/originais/18.jpg) permite ler R30 em R1 (0,30 Ω). D11 traz DX na foto 22. As fotos 22 e 23 não permitem seguir os comandos de PU1 até as portas dos MOSFETs na face oposta. Mantive a atribuição hipotética de PQ9, PQ16 e PQ17.

## Revisão 05

A [foto 20](../fotos/originais/20.jpg) mostra a gota azul XG1 no verso, entre a região de U4 e a de R20. O proprietário confirmou que a gota cobre os **três terminais da peça preta colada ao transformador T1**, identificada provisoriamente como XQ1. O revestimento impede ver as soldas e seguir as trilhas sob a gota. O disco azul C17, visível na [foto 5](../fotos/originais/05.jpg), é outro elemento.

O bloco **CH ?** representa a hipótese de que XQ1 atue como chave do primário. Posteriormente, as micrografias M13 e M14 indicaram o [MOSFET SemiHow HCI70R600](https://www.semihow.com/admin/product2/down.php?prdcode=2401120082&no=1). O circuito da revisão 09 incorpora a pinagem do candidato e preserva a dúvida sobre o cobre encoberto. A posição de R20 e sua marcação R470 (0,47 Ω) sugerem a possibilidade de sensoriamento de corrente. A ligação tracejada entre XQ1 e R20 requer confirmação. XBR1, a provável ponte com quatro terminais, fica junto ao filtro de entrada.

## Revisão 04

O proprietário descreveu quatro terminais finos e leu o final **406** em XBR1. A identificação como ponte retificadora é provável. Na [foto 15](../fotos/originais/15.jpg), o grupo de quatro soldas alinhadas fica à esquerda do centro da placa. Duas trilhas largas saem da área do filtro e chegam às duas soldas centrais. Destas partem dois traços finos em direção às posições D2 e D1. Esse percurso é compatível com as entradas de corrente alternada da ponte. A polaridade das soldas externas segue em aberto.

O intervalo médio na imagem é de cerca de 48 pixels entre soldas. Na escala provisória de 75 mm para aproximadamente 675 pixels de largura da placa nessa região, isso dá um passo da ordem de 5 mm. O intervalo de 4,83 a 5,33 mm da [GBL406, página 4](https://www.diodes.com/datasheet/download/GBL406-GBL408.pdf#page=4) é compatível com essa estimativa. O mesmo final aparece em outras famílias, como a [GBU406](https://www.diodes.com/datasheet/download/GBU406.pdf#page=1). A geometria e a leitura parcial ainda não permitem distinguir o modelo.

## Revisão 03

O proprietário identificou XC2, o menor dos dois eletrolíticos pretos do primário, como **CapXon de 33 µF / 400 V**. A ligação em paralelo com XC1 (68 µF / 400 V) permanece uma hipótese. As fotos não permitem estabelecer a capacitância equivalente do conjunto.

## Leituras da revisão 02

Na [foto 16](../fotos/originais/16.jpg) aparecem as inscrições **LM5121** e **MH** em PU1. O [manual da Texas Instruments](https://www.ti.com/lit/ds/symlink/lm5121.pdf) mostra o circuito de referência na página 1 e as funções dos terminais nas páginas 3 e 4. Os nomes dos pinos a seguir vêm desse manual. As associações com componentes da placa são hipóteses baseadas nas fotos 5, 9 e 16.

| Pinos de PU1 | Função no LM5121 | Associação a verificar na placa |
| --- | --- | --- |
| 1 DS e 2 DG | Referência de fonte e comando do MOSFET de desconexão | Região de PD15 e PR32, possível PQ9 |
| 3 CSN e 4 CSP | Medição diferencial de corrente | PR6, PR5 e o par PR22 e PR78 |
| 16 LO | Comando da chave inferior | PQ17 na hipótese desenhada |
| 18 SW e 19 HO | Nó chaveado e comando da chave superior | XL2 e PQ16 na hipótese desenhada |
| 20 BST | Alimentação do comando superior | PC98 e PD16 |

A leitura inicial de PQ16 na [foto 5](../fotos/originais/05.jpg) foi B030 / N10R. As micrografias M07 e M08 da revisão 07 mostram esse código nas duas peças. A atribuição dos comandos de PU1 e a derivação dos 54 V a partir de 22 V permanecem hipóteses.

Na [foto 17](../fotos/originais/17.jpg), D6 exibe **10T100**. Na [foto 18](../fotos/originais/18.jpg), U4 exibe **uP9307PSAA** e **2210**. A pinagem de U4 permanece em aberto. A [foto 19](../fotos/originais/19.jpg) permite reler 2613 em R37 e R38 e R470 em R20.

O caminho da rede até T1 e a malha U7–U8–U4 estão incompletos. A hipótese de um conversor flyback ainda requer confirmação. Os valores nominais inscritos nos componentes não são medições das tensões de operação.

## Arquivos editáveis e validação

O KiCad CLI 10.0.9 leu o esquema e a biblioteca e exportou a lista de conexões e o PDF. O desenho reúne 53 símbolos, incluindo cinco marcadores de solda e a posição vazia D2. Há terminais em aberto por falta de evidência e os símbolos foram excluídos da simulação, da lista de materiais e da transferência para PCB. O mapa físico da placa constitui um projeto independente.

O script opcional `gerar_esquema.py` usa apenas a biblioteca padrão do Python. Executá-lo substitui o esquema, a biblioteca e a tabela local de bibliotecas. Preserve as alterações manuais antes de regenerar. Após uma revisão, atualize as exportações pelo KiCad. Ao exportar o PDF, desative a moldura padrão para preservar o cabeçalho e o rodapé próprios do desenho. Na linha de comando, use `sch export pdf --exclude-drawing-sheet`.

**Uso documental. Não utilizar para fabricação, ligação dos chicotes ou energização.**
