# Fonte do UniFi Dream Router · revisão 09

**[Inspeção 3D offline](inspecao/README.md)** · **[Filme narrado de 14min57s, legendas e capítulos](filme/README.md)** · [Downloads da revisão](https://github.com/tarikdsm/Placa_potencia_DM/releases/tag/placa-09)

[Esquema em seis páginas](kicad/Circuitos.pdf) · [Prancha A1](kicad/UDR_09.pdf) · [Projeto KiCad](kicad/UDR_09.kicad_pro) · [Modelo GLB](3d/UDR_09.glb) · [Montagem STEP](modelo/MECANICA.md) · [Cena Blender](3d/UDR_09.blend) · [Simulações](simulacao/README.md) · [U7 e PU1 em SPICE](simulacao/fabricante/README.md) · [Fio preto, D6 e D11](simulacao/retorno/README.md) · [Inventário](dados/inventario.csv) · [Redes](dados/redes.csv)

![Montagem em perspectiva com a entrada à direita e T1 à esquerda](3d/frente.png)

A placa traz **11-03259-07** e a etiqueta traz **113-03259-12**. A reconstrução coloca as 119 posições catalogadas no mesmo esquema e na mesma placa. É possível seguir a hipótese de conversão inteira no KiCad e desmontar o modelo em 3D. A conexão exata de todas as peças e a identidade de vários semicondutores continuam em investigação.

**Estudo documental.** O circuito tem conexão à rede e capacitores que [podem manter energia perigosa após o desligamento](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333). Não fabricar, energizar, usar como instrução de reparo ou deduzir a pinagem de um chicote a partir das cores. Não há ensaios físicos, validação de isolamento, certificação de materiais nem análise térmica do exemplar.

## Como explorar

- No navegador, baixe o [arquivo de inspeção](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Inspecao_UDR.html). Consulte a montagem, a sobreposição das trilhas a 13 fotos alinhadas, o corte do transformador e as curvas simuladas. O [guia](inspecao/README.md) descreve a busca por pino, foto e sinal de evidência.
- Em [Frente e verso](analise/faces/README.md), compare 16 fotos alinhadas com a R09 e com a [variante óptica](kicad/UDR_09_Comparacao.kicad_pcb). Use `./dm faces` ou [baixe o arquivo offline](https://github.com/tarikdsm/Placa_potencia_DM/raw/refs/heads/main/revisao09/analise/Frente_e_verso.html). Esse complemento de `main` também permite buscar diretamente as 14 micrografias.
- No KiCad 10, abra [UDR_09.kicad_pro](kicad/UDR_09.kicad_pro) mantendo as pastas irmãs. Use o [editor de esquemas](kicad/UDR_09.kicad_sch) e o [editor da placa](kicad/UDR_09.kicad_pcb) para selecionar uma referência e localizar o componente correspondente. A folha A1 divide a fonte em seis blocos. Cada símbolo tem campos de evidência, fotografias e atribuições por terminal. A tecla **Alt + 3** abre a montagem. Os 107 modelos VRML estão em [volumes](kicad/volumes).
- Nas propriedades da placa, as camadas de usuário separam os eixos observados nas fotos, as soldas S1 a S42, os contornos aproximados do cobre e as anotações. F.Cu e B.Cu representam uma solução de interligação com duas faces. A quantidade de camadas do original permanece indeterminada.
- No FreeCAD, abra o [STEP](3d/Placa_UDR_09.step) com `./dm mecanica`. Os 110 grupos incluem o cobre exportado pelo KiCad e os componentes como sólidos. O [guia de mecânica](modelo/MECANICA.md) indica as convenções de medida e as simplificações.
- No [Blender](3d/UDR_09.blend), o quadro 1 mostra o conjunto montado. O 125 separa os componentes e as camadas de T1. A animação de inspeção dura 10 s. Há seis câmeras e coleções por circuito. Cada referência contém os campos do inventário. O [GLB](3d/UDR_09.glb) está em metros e inclui os fios encurtados, cola, soldas e os quatro enrolamentos. No KiCad os chicotes longos, a cola e o interior de T1 são omitidos para facilitar a inspeção.
- A [foto 01](../fotos/originais/01.jpg) define a orientação da frente. As coordenadas usam milímetros e crescem para a direita e para baixo. O canto superior esquerdo é a origem. O verso já foi convertido para esse referencial. A [foto 14](../fotos/originais/14.jpg) sustenta a escala aproximada de 100 × 75 mm. A espessura de 1,6 mm é uma convenção do modelo.

![Verso com a máscara, a região de U4, o optoacoplador e os conversores](3d/verso.png)

## O que está desenhado

| Registro | Cobertura e interpretação |
|---|---|
| [Posições](dados/inventario.csv) | 106 corpos, 5 locais livres, 7 posições com montagem a rever e 1 cobertura de resina. As referências iniciadas por X são locais. |
| [Terminais](dados/pinos.csv) | 313 terminais. As três extensões de dreno dos DFN não acrescentam pinos. O prefixo `+` indica cobre aparente no trecho local de 104 terminais. `~` marca 133 inferências e `?` identifica 63 atribuições hipotéticas. Em 13 terminais, `-` preserva uma lacuna. |
| [Soldas](dados/terminais.csv) | 42 observações numeradas. S34 é uma marca de borda sem atribuição. X1, X2 e X3 marcam as três posições estimadas sob a resina. |
| [Redes](dados/redes.csv) | 300 terminais associados a 69 redes. Uma mesma rede pode combinar trechos observados e conjecturais. Os retornos HOT e SEC permanecem separados. |
| [Percursos](dados/trechos.csv) | 583 segmentos. Há 156 guiados pelas fotos, 126 definidos manualmente por inferência e 301 calculados por busca A*. O desenho inclui 54 vias e 26 zonas. |
| [Montagem](dados/montagem.json) | 26 componentes na frente, 80 no verso. O GLB tem 520 malhas, 110 grupos e 387.126 triângulos. |

A presença de um traço não comprova a continuidade entre as suas extremidades. A busca A* recebe pares de terminais definidos pelo modelo e procura um caminho livre na grade. **Ela não descobre o destino de uma trilha escondida.** Os contornos das zonas, as larguras, as vias e os corpos sem cotas são aproximações. Os 13 terminais em aberto recebem o marcador X no esquema para registrar a ausência de atribuição. Esse marcador não comprova que o pino real esteja desconectado.

### Limites que mudam a interpretação

Dos 13 terminais em aberto, **oito estão em posições com corpo visível**. São U4.4, U4.9, U4.10, R58.1, R59.2, R34.2 e as duas pontas de PR11. Os demais são XSM5.1, R66.1, R61.2, XSM6.2 e XSM7.2, ao lado de U9. As nove redes `U9_1` a `U9_4`, `U9_6` a `U9_8`, `U9_L` e `R58_59` abrangem apenas pares de ilhas. Elas não revelam o destino além do trecho identificado. U9, D2, R21, D13 e PC56 têm ilhas propostas no circuito mesmo estando vazios. A hipótese é de montagem sem esses componentes.

Os valores marcados com interrogação abrangem leituras parciais, capacitores sem código e resistências pequenas. A entrada em [placa.txt](dados/placa.txt) conserva cada dúvida. As prioridades para uma futura revisão são a pinagem de U4, a confirmação do prefixo e das ligações de XQ1, a ligação de R34, a identidade de D6 e D11, a classe de C17, os valores das redes de controle, a ordem dos filtros e os quatro condutores de cada saída. Dados úteis incluem esquema de fábrica, fotos da placa nua, cotas do fabricante e um relatório de continuidade de laboratório qualificado. O diagnóstico de falha de memória do roteador continua fora do alcance destas imagens.

O [guia de fotos](inspecao/README.md#guia-de-fotos) identifica os terminais que ainda faltam em três regiões. O visualizador também aceita o atalho `#guia` para mostrar o ponto na imagem e saltar à ilha correspondente na placa.

## Evidência visual

A revisão usou as 23 fotos, as [14 micrografias](../fotos/microscopia.csv) e as quatro filmagens existentes. O [registro das fotos do verso](dados/registro.csv) alinha doze imagens à foto 07 por descritores SIFT e homografia robusta. Há 5.249 correspondências aceitas. Os resíduos medianos de reprojeção variam de 0,023 a 0,056 mm na escala adotada. Eles quantificam a concordância entre imagens do plano. A escala absoluta, a distorção de lente e a paralaxe das peças altas permanecem fontes de erro.

| Imagem ou instante aproximado | Uso na reconstrução |
|---|---|
| [01](../fotos/originais/01.jpg), [05](../fotos/originais/05.jpg), [06](../fotos/originais/06.jpg), [12](../fotos/originais/12.jpg) | Orientação dos chicotes, polaridade sugerida pelas faixas dos capacitores, posição e rotação das três chaves na frente. |
| [07](../fotos/originais/07.jpg), [08](../fotos/originais/08.jpg), [21](../fotos/originais/21.jpg) | Alinhamento do verso. Trechos que chegam a R23, R22, C21 e R34. As duas pistas diagonais perto da gota foram representadas separadamente. |
| [15](../fotos/originais/15.jpg), [16](../fotos/originais/16.jpg), [22](../fotos/originais/22.jpg), [23](../fotos/originais/23.jpg) | Ponte, filtro, ilhas dos shunts, área de PU1, soldas e trilhas dos três fios de T1. |
| [IMG_9553](../fotos/filmagens/IMG_9553.mov), início a 12 s | Entrada e trajetória dos chicotes. A flexão muda a posição dos fios no espaço. |
| [IMG_9554](../fotos/filmagens/IMG_9554.mov), 1 e 5–11 s | C23 e perfis das peças pretas. O enquadramento não fornece o código de XQ1. |
| [IMG_9556](../fotos/filmagens/IMG_9556.mov), 10–13 s | Alturas relativas, fita, cola e eletrolíticos na frente. |
| [WhatsApp](../fotos/originais/WhatsApp_170105.mp4), 11–35 s | Gota, U4, optoacoplador, U9, L7, PU1, saídas, ponte e T1 em sequência. |

### A diagonal próxima à gota azul

Em cinco imagens, [124 perfis de brilho](analise/faces/eixos.csv) favorecem o alinhamento da pista com XSM2.1. O [estudo das duas faces](analise/faces/README.md) explica por que vale testar a via próxima a G na rede de leitura de corrente, em vez de atribuí-la ao comando de XQ1. A segunda solução permite comparar os caminhos de `CS_PRI` e `G_PRI` sem mudar o esquema nem os 13 terminais em aberto. O trecho de 6,84 mm sob a cola continua hipotético.

## O que a documentação externa acrescenta

Não foi localizado um esquema de fábrica para os dois identificadores da placa. No [índice público do processo SWX-UDR](https://fccid.io/SWX-UDR), os dois documentos de esquema aparecem apenas como metadados. As [especificações do UDR](https://techspecs.ui.com/unifi/cloud-gateways/udr) descrevem o aparelho e a [desmontagem independente](https://elmoret.substack.com/p/ubiquiti-ultimate-dream-router-teardown) ajuda a interpretar as saídas. A serigrafia local indica **22 V em J3** e **54 V em XJ2**. A ordem elétrica atribuída aos fios ainda é uma hipótese.

### T1 e a retificação no retorno

A [especificação ATQ27-455 da Semitel, versão I, pp. 3, 4 e 7](https://www.semitelint.com/download_detail_74e1jUltPYLMrhzK6ECpi3re4poKWQueoWqFWS6Z4BA#page=3) coincide com a marcação, a disposição dos pinos, o pino 4 reduzido e as três saídas. A correspondência é forte. A ficha caracteriza o modelo de referência. O exemplar da fotografia não foi medido.

| Seção | Pontas e fase na ficha | Representação |
|---|---|---|
| N1 | **3** → 4, 16 espiras | Início pontuado em 3. Dois fios de 0,4 mm em paralelo. |
| N2 | **A** → B, 4 espiras | Início em A, dois fios de 0,6 mm. A corresponde ao condutor claro, B ao de tubo preto. |
| N3 | **4** → 5, 15 espiras | Continuação do primário em série no ponto 4. Dois fios de 0,4 mm. |
| N4 | **2** → 1, 3 espiras | Fio de 0,3 mm. Alimentação auxiliar proposta por D9, R1 e XC6. |
| C | Folha de cobre com 6 mm de largura | Derivação próxima ao pino 5. Atribuição ao amarelo pelo local de saída e pelo cobre da foto 22. |

![Detalhe de T1, dos três fios e da chave com aba metálica](3d/transformador.png)

O proprietário confirmou **branco em T1_WHITE, S33**, **preto em T1_BLACK, S32**, e **amarelo em T1_YELLOW, S24**. Pela fase da ficha, com XQ1 conduzindo, a tensão de A em relação a B fica negativa. Se A estiver no positivo de 22 V, B sobe e D6 bloqueia. Quando XQ1 abre, B se aproxima de uma queda de diodo abaixo do retorno secundário, e a corrente passa de SEC por D6, pelo enrolamento e pela saída. As tensões são relativas a cada lado da barreira. O amarelo ligado à folha explica a terceira saída sem exigir uma tomada central.

O primário tem 16 + 15 = 31 espiras. A razão primário/secundário é 7,75. A razão entre auxiliar e secundário é 0,75. A ficha informa 700 µH ±10% entre 3 e 5 com 1 V eficaz a 100 kHz. Essa frequência é a condição de medição. A média das cinco amostras é 706,40 µH. A dispersão média é 3,34 µH e o limite é 25 µH. As médias de resistência são 120,18 mΩ em 3–5, 8,31 mΩ em A–B e 53,76 mΩ em 2–1. As dimensões médias de 27,37 × 27,10 × 16,51 mm orientam o invólucro. O caminho das espiras e as cores internas no corte são ilustrativos.

O [estudo do fio preto e dos diodos](simulacao/retorno/README.md) compara três aproximações para D6, dois extremos de um possível supressor em D11 e o efeito de carregar a porta de XQ1. É possível obter os mesmos 22 V na saída com pulsos muito diferentes em D6. O pico de um dos cenários sobe de 89,85 para 114,43 V ao refinar o cálculo. Os 100 V de comparação vêm de uma hipótese de leitura da inscrição e não estabelecem um limite para o componente da placa.

A [comparação dos encapsulamentos em seis fotografias](analise/DIODOS.md) encontrou 1,86 a 1,90 mm entre as duas soldas pequenas de D6. O formato favorece a família TO-277 em D6 e SMB em D11. O código `10T100` também aparece em uma peça TO-252 de dimensões incompatíveis. A identidade de ambos continua em aberto.

### Capacitores cinza e chave colada a T1

O segundo lote de micrografias resolve duas inscrições de capacitância e restringe a identidade da chave. As quatro imagens originais têm 2592 × 1944 pixels. Seus códigos SHA-256 constam do [registro do microscópio](../fotos/microscopia.csv). A posição das peças foi inferida com a [foto geral](../fotos/originais/01.jpg), as distâncias entre soldas e as cotas publicadas.

| Evidência | O que é legível | Proposta adotada |
|---|---|---|
| [M11](../fotos/originais/Dino-lite/Placa_2026-12-17_20-16-24_883102.png) | Símbolo da Europtronic, `0.33 µF`, `MPX2` e parte da categoria climática | **C23, 330 nF** entre as linhas antes de XL1. S7 e S9 estão a 15,24 mm no mapa. O nome impresso no PCB também pode ser CX3. |
| [M12](../fotos/originais/Dino-lite/Placa_2026-12-17_20-16-39_415251.png) | `0.1 µF K`, `X2` e as indicações de 275 V~ e 305 V~ | **XC5, 100 nF** do outro lado das bobinas. S11 e S13 estão a 10,16 mm. A ligação sob o corpo junto a S13 é inferida. |
| [M13](../fotos/originais/Dino-lite/Placa_2026-12-17_20-17-09_766137.png) | Final `0R600` e círculo abaixo da marcação | A face marcada fica voltada para o pequeno eletrolítico XC6. A peça tem uma aba curta sem furo aparente. |
| [M14](../fotos/originais/Dino-lite/Placa_2026-12-17_20-17-52_293086.png) | Leitura compatível com `…CI70R600`. Parte da linha acima parece `…24Wg` | **XQ1, provável SemiHow HCI70R600**, MOSFET de canal N. O começo da identificação não está inteiramente nítido. |

O [desenho das marcações MPX2, p. 9](https://www.micros.com.pl/mediaserver/info-kmkp%2047310k7.5t.pdf#page=9) permite comparar o emblema, a posição da capacitância e a classe X2. A [tabela de dimensões da Europtronic, p. 4](https://datasheet.datasheetarchive.com/originals/crawler/europtronic.com/9397513deee6a11db9c4964979c6d17c.pdf#page=4) inclui um corpo de 18 × 16 × 10 mm com passo de 15 mm para 330 nF e outro de 13 × 12 × 6 mm com passo de 10 mm para 100 nF. Essas são as dimensões de referência no modelo. Existem variantes. O catálogo não estabelece sozinho os códigos comerciais completos. Nem C23 nem XC5 é o disco azul C17 entre os dois domínios.

O [catálogo da SemiHow](https://www.semihow.com/product/product.php?catcode=10000000&ptype=list) associa o infixo I ao encapsulamento TO-262 nessa referência. A [ficha do HCI70R600, pp. 1, 2 e 7](https://www.semihow.com/admin/product2/down.php?prdcode=2401120082&no=1#page=1) mostra a ordem **porta, dreno, fonte** da esquerda para a direita com a marca de frente e as pernas para baixo. A revisão usa o passo de 2,54 mm, corpo de 10,2 × 8,65 mm, espessura de 4,7 mm e aba de 1,26 mm acima do plástico. A altura das pernas já cortadas permanece estimada. O desenho atribui a porta ao comando de U4, o dreno ao pino 3 de T1 e a fonte ao shunt R20, de 0,47 Ω. A resina oculta o cobre e impede comprovar esses destinos.

Na ficha, a tensão máxima entre dreno e fonte é de 700 V. A resistência de condução a 10 V na porta e 2,2 A de dreno vale 0,52 Ω típica e 0,60 Ω máxima. A capacitância de saída típica de 18 pF vale **a 400 V e 1 MHz**. A figura 5 mostra que ela varia com a tensão. Os resultados do filme com chave equivalente são um cenário de comparação. Um pico simulado abaixo de 700 V não estabelece margem de operação na unidade real.

Nos [19 ensaios ligados às novas micrografias](simulacao/microscopia/README.md), a capacitância de saída foi integrada em função da tensão e testada no modelo do flyback. A 127 V, a dispersão média de T1 levou o dreno a cerca de 430 V. A dispersão máxima levou a cerca de 695 V. Com C2 de 1 nF, o cálculo saiu da faixa de 700 V da ficha. O comportamento acima desse limite não é modelado. Também foi examinada a troca dos dois capacitores X2. Com impedâncias simétricas de teste, a diferença não chegou a 0,001 dB. O passo dos terminais é uma pista mais útil para a posição.

### Por que os dois cerâmicos estão no lado do fio branco

Na [foto 07](../fotos/originais/07.jpg), com o texto do verso legível, uma faixa escura vertical separa C25 do cobre que chega à aba de D6 e a T1_BLACK. A ilha à direita de D13 está do lado de T1_WHITE. Uma segunda faixa, horizontal, divide as áreas junto a C33 e C25. As [fotos 08](../fotos/originais/08.jpg) e [22](../fotos/originais/22.jpg) reforçam a leitura. Por isso a folha 2 representa C25 e C33 entre V22_BR e SEC, com grau de inferência nos quatro terminais. A polaridade do componente ausente em D13 continua hipotética.

No [visualizador](inspecao/README.md), use `C25.2` para comparar esses limites. Busque `U9.4` para seguir o trecho até R66.2. Em `R58.2`, compare 08 com 18. A faixa sai da junção dos dois resistores e desaparece sob U4. A ligação com um pino específico ficou em aberto. Em 08 também há duas diagonais curtas na região de U7. O esquema propõe R42 no ramo superior do divisor e R41 junto ao retorno, com a malha de R47 e XSM12 entre a referência e o cátodo.

Os [16 ensaios com os modelos da TI](simulacao/fabricante/README.md) mostram que dois divisores diferentes, um antes e outro depois de L7, permitem obter médias de 21,995 e 22,005 V no conector. As ondulações na referência são muito diferentes. A tensão nominal não resolve o destino de R42. No elevador, a versão com LM5121 atinge 52,853 V no aumento de carga. Ao carregar a saída a partir de zero em outro ensaio, o mesmo controlador chega a 62,27 V. Os valores dos passivos de compensação e as condições iniciais são hipóteses.

### Quais são os três MOSFETs do elevador?

As duas linhas de código, a posição do ponto do pino 1, o formato da cavidade circular e a distância entre os contatos permitem testar uma família de encapsulamentos. As fotos da frente mostram oito contatos curtos, sem as pernas dobradas de um SOP-8. As fichas abaixo são compatibilidades de marcação e dimensões. Mais de um fornecedor pode usar os mesmos códigos.

| Posição e inscrição | Componente compatível | Condição de catálogo |
|---|---|---|
| [PQ17 em M07](../index.html#M07) e [PQ16 e PQ17 em M08](../index.html#M08) · B030 / N10R | [CYStek MTB030N10RH8, pp. 1, 3 e 10](https://ftp01.cystekec.com/MTB030N10RH8.pdf#page=10) | Canal N de 100 V. Resistência típica de 26 mΩ a 10 V de porta e 6 A, 34 mΩ a 4,5 V e 5 A. |
| [PQ9 em M09](../index.html#M09) · D011 / N10R | [Kingwell KWD011N10RH8, pp. 1, 3 e 9](https://www.kingwell-tw.com.tw/fileauth.php?file=upload%2Fcategory%2F174643709952.pdf&filename=KWD011N10RH8_DFN5x6_KW.pdf#page=9) | Canal N de 100 V. Resistência típica de 9,2 mΩ a 10 V de porta e 11,5 A, 12,8 mΩ a 4,5 V e 9,5 A. |

Os desenhos H8 de 5 × 6 mm mostram fontes nos terminais 1 a 3, porta no 4 e dreno nos terminais 5 a 8. Com o texto na posição de leitura, o ponto de identificação fica embaixo à esquerda. O passo de 1,27 mm e essa ordem já eram os adotados. As inscrições do modelo foram giradas de acordo com o ponto. A cavidade maior acima do texto é diferente da marca de orientação. Os códigos de quatro caracteres sob a identificação são compatíveis com dados de lote e não foram usados para selecionar uma referência.

As fichas mostram **uma área metálica na face inferior** que continua até o lado dos drenos. As dimensões centrais de D1 e E1 dão 4,01 × 3,475 mm. Adotamos uma extensão na ilha 5 dos três componentes e recalculamos as rotas que invadiam o novo cobre. Isso preserva as oito funções de terminal por peça e as três redes de cada transistor. A geometria real da ilha e a abertura na máscara ficam escondidas. Na [inspeção](inspecao/README.md), selecione `PQ17.5` e veja a extensão em relação às três ilhas adjacentes.

O par B030 é compatível com as chaves comandadas repetidamente. A peça D011 tem menor resistência típica e o circuito proposto a mantém em série com a alimentação. Isso reforça a interpretação visual de PQ9, mas os valores de catálogo não provam a ligação de DG, LO ou HO. No [ensaio com PU1](simulacao/fabricante/README.md#4--troca-dos-transistores-do-elevador), ao aproximar os três transistores pelas fichas, o mínimo no degrau de carga mudou apenas 1,46 mV. As formas de onda de porta ajudam a distinguir as duas simulações.

### Diagramas para comparação

| Documento | O que permite verificar | Limite da analogia |
|---|---|---|
| [TI PMP41015 · esquema](https://www.ti.com/lit/pdf/TIDMD62) | Comparar o flyback de 24 V com realimentação óptica, proteção do dreno e alimentação auxiliar. | Não determina a pinagem do uP9307PSAA. |
| [TI PMP11753 · esquema](https://www.ti.com/lit/pdf/TIDRLO1) | Examinar como uma fonte com controle pelo primário realimenta a saída. | A presença de U8 e U7 nesta placa favorece uma malha óptica. |
| [TI PMP11422 · esquema](https://www.ti.com/lit/df/tidrk11/tidrk11.pdf) e [LM5121, pp. 3–7 e 32](https://www.ti.com/lit/ds/symlink/lm5121.pdf#page=3) | Comparar uma chave de desconexão, duas chaves síncronas, leitura diferencial, alimentação de porta e divisor de realimentação. | As resistências de ajuste e as frequências daqui são desconhecidas. |
| [Lite-On LTV-1008, p. 3](https://xonstorage.z8.web.core.windows.net/pdf/liteon_ltv1008tpg_apr22_xonlink.pdf#page=3) e [TI TL432, DBZ](https://www.ti.com/lit/ds/symlink/tl431.pdf) | Compatibilidade de U8 e U7 com os códigos 1008 e T4A3. No TL432 DBZ, 1 é REF, 2 é K e 3 é A. | O TL431 em DBZ troca REF e K. O código de topo sozinho não identifica uma peça de maneira exclusiva. |
| [Yangjie G15M](https://img.pcbx.com/dev/file/part/spec/G15M-F1-0000HF-Yangjie.pdf#page=1) | Marca possível para D10 junto de R37, R38 e C2. | As fotos também comportam a leitura G1SM. D6 e D11 continuam sem fabricante definido. |

No elevador, o modelo associa PQ9 à desconexão, PQ17 a LO e PQ16 ao comando alto. Dois resistores R060 em paralelo resultam em 30 mΩ. O limiar típico de 75 mV do LM5121 corresponderia a 2,5 A **de pico no indutor**. A faixa de 65,5 a 87,5 mV sobre a temperatura especificada equivale a aproximadamente 2,18–2,92 A, antes dos erros do shunt e da fiação. Não se pode atribuir essa corrente ao conector de 54 V. O bloco 121 foi tratado como 120 µH somente nos cálculos.

![Separação das camadas na cena de estudo](3d/explodida.png)

## Conferência dos downloads

O [manifesto SHA-256](SHA256SUMS.txt) inclui os 24 arquivos publicados na [edição placa-09](https://github.com/tarikdsm/Placa_potencia_DM/releases/tag/placa-09). A conferência funciona sem rede e lê as somas do repositório. Para conferir só os itens que baixou, use `./dm downloads --pasta "$HOME/Downloads"`. Para conferir o lote completo em `resultados/`, use `./dm downloads --todos`. É possível usar `sha256sum -c SHA256SUMS.txt` dentro da pasta que contém os arquivos e a lista de somas.

No ambiente de produção, depois de gerar o filme e os pacotes, `./dm downloads --preparar` substitui as cópias de distribuição e a lista de somas em `resultados/`. Ele não altera o manifesto desta pasta nem envia arquivos ao GitHub. Os hashes de uma nova renderização ou de um ZIP refeito podem variar.

## Reprodução e validação

A fonte de dados é [placa.txt](dados/placa.txt), junto com [terminais.csv](dados/terminais.csv) e o índice de fotos da [revisão anterior](../kicad/posicoes.csv). A regeneração substitui os produtos gerados. Preserve alterações manuais antes de executar. Para validar sem regenerar, use o primeiro comando.

```bash
./revisao09/cad.sh conferir
./revisao09/cad.sh
./revisao09/cad.sh estudio
python3 revisao09/analise/registrar.py
```

A segunda linha recria o esquema, o PCB, a biblioteca de símbolos e de encapsulamentos, PDFs, GLB, VRML e tabelas. A terceira inclui o Blender e as imagens. A última recalcula o registro de fotos e salva as vistas intermediárias em `.local/analise/registro`. O ajuste depende da versão do OpenCV.

Ambiente de referência Linux com Python 3.11, [dependências do projeto](../requirements.txt), [dependências desta revisão](requirements.txt), fontes Liberation Sans e Mono, compilador C++17, KiCad CLI 10.0.9 e Blender 5.3.1. A cena tem materiais, luzes, câmeras e animação gravados no próprio arquivo.

O validador compara a netlist XML com o inventário das 119 referências e as 69 redes. O DRC confere a paridade após preencher as zonas. O ERC usa terminais passivos e marcação explícita das lacunas. Os testes conferem a consistência entre os arquivos e as regras geométricas do projeto. Eles não verificam se as atribuições de pinos estão certas. O teste do GLB lê os vértices, verifica os destinos dos três fios e compara as projeções convexas dos corpos a mais de 0,32 mm da superfície de cada face, excluídos os fios externos, a resina e a cola. Ele não testa tolerâncias de montagem.
