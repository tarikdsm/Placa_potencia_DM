# A fonte do UniFi Dream Router

## Como a fonte gera 54 V para PoE? · Documentário de 20 minutos

[![Uma placa, quatro espiras e duas tensões de saída](documentario/capa.jpg)](https://www.youtube.com/watch?v=kKs-EwNNY8I)

**[Assistir no YouTube · Watch on YouTube](https://www.youtube.com/watch?v=kKs-EwNNY8I)** · [Baixar MP4 com os dois áudios e cinco legendas](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_20min_Multilingue.mp4) · [Corte em português](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_YouTube_pt-BR.mp4) · [English MP4](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_YouTube_en.mp4) · [Chamada de 40 s](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Short_pt-BR.mp4) · [Downloads do documentário](https://github.com/tarikdsm/Placa_potencia_DM/releases/tag/filme-20min)

**[Short de 50 s · 22 V ou 54 V?](https://www.youtube.com/shorts/X_ccejruPjs)** Quando uma câmera PoE liga a visão noturna, qual das saídas da fonte sente a mudança? [Como simulamos o circuito](documentario/noite/README.md#de-onde-vieram-os-números) · [PT-BR · EN · ES · 简体中文 · 한국어](documentario/noite/README.md) · [Baixar o Short multilíngue](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/short-noite/UDR_Noite_Multilingue.mp4)

O secundário de potência tem quatro espiras. Como ele alimenta as saídas de 22 V e 54 V? O filme reconstrói a montagem da placa, abre o transformador em camadas e acompanha a resposta dos dois conversores a um aumento de carga simulado. São **16 capítulos em 1440p**, com narrações sintéticas em português brasileiro e inglês. Há legendas nos dois idiomas, em espanhol, chinês simplificado e coreano.

[Guia do documentário](documentario/README.md) · [Evidências por capítulo](documentario/evidencias.md) · [Kit para o YouTube](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Kit_YouTube.zip)

**Transcrições** · [Português](documentario/transcricao.pt-BR.md) · [English](documentario/transcricao.en.md) · [Español](documentario/transcricao.es.md) · [简体中文](documentario/transcricao.zh-Hans.md) · [한국어](documentario/transcricao.ko.md)

## Por dentro da fonte · Filme em 3D

[![Por dentro da fonte do UniFi Dream Router](revisao09/filme/capa.jpg)](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Por_dentro_da_fonte_legendado.mp4)

[Todos os downloads](https://github.com/tarikdsm/Placa_potencia_DM/releases/tag/placa-09) · [Prévia de 45 s](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Previa_45s.mp4) · **[Assistir com legendas fixas](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Por_dentro_da_fonte_legendado.mp4)** · [MP4 com legenda selecionável](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Por_dentro_da_fonte.mp4) · [Transcrição](revisao09/filme/transcricao.md) · [Material de publicação](revisao09/filme/README.md)

O que faz o terceiro fio do transformador? Em **14min57s**, o filme acompanha o caminho da energia, abre o ATQ27-455 em camadas e testa a resposta da fonte a uma mudança de carga. São 13 capítulos em Full HD com narração sintética e legendas em português do Brasil.

## Revisão 09 · Placa, esquema e simulações

**[Baixar o modelo 3D interativo](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Inspecao_UDR.html)** · [Guia de inspeção](revisao09/inspecao/README.md) · [Revisão atual](revisao09/README.md) · [Esquema em seis páginas](revisao09/kicad/Circuitos.pdf) · [KiCad](revisao09/kicad/UDR_09.kicad_pro) · [Blender](revisao09/3d/UDR_09.blend) · [GLB](revisao09/3d/UDR_09.glb) · [STEP para FreeCAD](revisao09/modelo/MECANICA.md) · [Simulações](revisao09/simulacao/README.md) · [Ensaios com os modelos da TI](revisao09/simulacao/fabricante/README.md) · [Filtro e XQ1 em simulação](revisao09/simulacao/microscopia/README.md) · [Fio preto, D6 e D11](revisao09/simulacao/retorno/README.md)

![Reconstrução da fonte R09, com os chicotes e o transformador ATQ27-455](revisao09/3d/frente.png)

A reconstrução liga 119 posições no esquema e na placa, com 106 corpos de componentes e 69 redes propostas. Dos 313 terminais, 300 têm alguma atribuição, inclusive em trechos locais e hipotéticos. **13 terminais ficaram sem atribuição, oito deles em peças montadas.** O modelo combina fotografias, dados do fabricante e hipóteses de engenharia. A documentação indica a procedência de cada ligação. É um estudo sem validação física. Não fabricar ou energizar.

Com o arquivo **Inspecao_UDR.html** salvo no computador, abra-o no Chrome. Busque `T1_YELLOW` para destacar S24 no verso. Em **Trilhas**, selecione uma ilha para comparar as fotos alinhadas. A tecla `F` esconde o desenho. Experimente `C25.2` nas fotos 07, 08 e 22. Em **T1**, afaste as camadas do transformador. Em **Simulação**, compare os cenários e leia as amostras com o cursor. O arquivo funciona offline.

Para ver as 13 ligações em aberto, use **Guia de fotos** no visualizador. As regiões de [U4](revisao09/inspecao/guia_U4.png), [PR11](revisao09/inspecao/guia_PR11.png) e [U9](revisao09/inspecao/guia_U9.png) também estão disponíveis como imagens.

## Comparar as duas faces

[Baixe o comparador offline](https://github.com/tarikdsm/Placa_potencia_DM/raw/refs/heads/main/revisao09/analise/Frente_e_verso.html) ou use `./dm faces`. Deslize entre a frente e o verso, consulte os pontos A a I e busque `M11` a `M14` para ver os dois capacitores cinza e a chave colada ao transformador.

A [análise da diagonal perto de U4](revisao09/analise/faces/README.md) favorece XSM2.1 como origem da faixa que chega a G. Uma [variante do KiCad](revisao09/kicad/UDR_09_Comparacao.kicad_pcb) compara os dois percursos possíveis. A continuidade sob a cola segue em aberto. O complemento está em `main` e preserva os arquivos da edição `placa-09`.

## Novos materiais

Coloque os arquivos em **`_InBOX/`** na raiz. A [triagem](acervo/README.md) guarda os originais no acervo local e deixa a pasta livre para o próximo lote. `./dm inbox --listar` mostra o que chegou e o que ainda exige análise.

## Arquivo fotográfico e visualizador anterior

**[Baixar o visualizador 3D](https://github.com/tarikdsm/Placa_potencia_DM/raw/refs/heads/main/Fonte-UDR-3D.html)** · [Projeto completo em ZIP](https://github.com/tarikdsm/Placa_potencia_DM/archive/refs/heads/main.zip) · [Vídeo narrado de 2min27s](video/Fonte_UDR.mp4) · [Esquema em PDF](esquema/Fonte_DM.pdf)

![Visualizador 3D com os componentes da fonte e o painel de pendências](visualizador/previas/placa.png)

O proprietário identificou o equipamento como **Dream Router com PoE**. A placa traz **11-03259-07** e a etiqueta da montagem traz **113-03259-12**. O problema relatado foi uma falha de leitura da memória do roteador. As imagens não demonstram que a fonte tenha causado a falha, nem que esteja em boas condições elétricas.

**Segurança.** Mantenha a placa fora da tomada. Evite tocar em soldas e terminais ou remover a gota azul. [Capacitores podem manter energia perigosa com a alimentação desligada](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333). A réplica é documental. Não há ensaio de isolamento, pinagem verificada, projeto para fabricação ou autorização de uso elétrico.

## Como consultar o acervo anterior

No Linux ou Windows, baixe [Fonte-UDR-3D.html](https://github.com/tarikdsm/Placa_potencia_DM/raw/refs/heads/main/Fonte-UDR-3D.html) e abra o arquivo no Chrome com **Ctrl + O**. A placa, as 37 fotos de consulta e o PDF funcionam offline. A aba **Pendências** situa 17 áreas de investigação na placa. Clique na peça para ver o que falta, consultar imagens e seguir as ligações. Use o **Caderno** para exportar notas e progresso em JSON. O [guia do visualizador](visualizador/LEIA-ME.md) inclui os atalhos, uma [vista explodida](visualizador/previas/explodida.png) e instruções para gerar o HTML.

Para consultar os vídeos, o [mapa fotográfico](index.html) e o [laboratório virtual](simulacoes/laboratorio.html), extraia o ZIP do projeto e abra `index.html`. Alternativamente, use `git clone https://github.com/tarikdsm/Placa_potencia_DM.git`.

| Atalho no Windows | O que abre |
| --- | --- |
| [Abrir.cmd](Abrir.cmd) | Mapa interativo com 23 fotos, [14 micrografias](index.html#microscopia) e [quatro filmagens](index.html#videos). Selecione uma face ou busque uma referência ou marcação. |
| [Placa-3D.cmd](Placa-3D.cmd) | [Placa editável no KiCad](revisao09/kicad/UDR_09.kicad_pcb). Use Alt + 3 para girar a montagem. Há também imagens da [frente](revisao09/3d/frente.png) e do [verso](revisao09/3d/verso.png). |
| [Esquema.cmd](Esquema.cmd) | [Esquema no KiCad](revisao09/kicad/UDR_09.kicad_sch). As propriedades de cada símbolo indicam hipóteses. |
| [Simular.cmd](Simular.cmd) | [Modelo didático integrado](revisao09/simulacao/Fonte_LTspice.cir) no LTspice. Use Run para calcular as curvas. |

O [inventário anterior](kicad/posicoes.csv) contém **113 posições**, 26 na frente e 87 no verso, incluindo cinco locais aparentemente desocupados e a área de cobertura azul. O [mapa](kicad/LEIA-ME.md) representa 31 trajetos visíveis e 42 pontos de solda. A escala é **aproximadamente 100 × 75 mm**, derivada da foto 14. As alturas 3D são ilustrativas. A letra X no início de uma referência indica um nome local.

O [esquema parcial](esquema/LEIA-ME.md) usa 53 símbolos, com [17 grupos locais de conexões](esquema/redes_locais.csv) inferidos visualmente. Os demais trajetos são hipóteses gráficas ou ficam em aberto. O mapa, o esquema e os modelos de simulação são arquivos independentes. Essa versão histórica não contém cobre roteado. A revisão 09 inclui uma proposta de roteamento.

## Microscopia de 17 de dezembro de 2026

Na [galeria Dino-Lite](index.html#microscopia), clique na imagem para ampliar a inscrição ou na referência para localizar a peça. As setas percorrem as fotos. O botão **Foto inteira** desfaz o enquadramento e o realce de contraste. O [registro em CSV](fotos/microscopia.csv) preserva os nomes originais, as leituras e os códigos de verificação SHA-256.

- [M03](index.html#M03) mostra **10T100** e [M04](index.html#M04) mostra **DX**. A [comparação das medidas em seis fotos](revisao09/analise/DIODOS.md) favorece a família TO-277 para D6 e SMB para D11. As inscrições e medidas ainda permitem mais de uma identificação.
- Compare [M07](index.html#M07), [M08](index.html#M08) e [M09](index.html#M09). PQ17 e PQ16 exibem **B030 / N10R**. PQ9 traz **D011 / N10R**. As inscrições, o ponto do pino 1 e o formato são compatíveis com [MTB030N10RH8 no par e KWD011N10RH8 em PQ9](revisao09/README.md#quais-são-os-três-mosfets-do-elevador). A atribuição de fabricante e de função na placa continua inferida.
- [M06](index.html#M06) mostra **T4A3** em U7 e [M02](index.html#M02) mostra **1008 • X** em U8. A [revisão 07 do esquema](esquema/LEIA-ME.md) explica a provável malha de realimentação e a diferença de pinagem entre TL432 e TL431.
- [M11](index.html#M11) e [M12](index.html#M12) mostram os dois capacitores de linha. [M13](index.html#M13) e [M14](index.html#M14) mostram a peça colada a T1. Consulte a [comparação entre as inscrições e os encapsulamentos](revisao09/README.md#capacitores-cinza-e-chave-colada-a-t1). A peça de quatro terminais com final **406** continua sem código completo.

## Acompanhe a energia pelas fotografias

**1. Entrada e proteção.** Na [frente](fotos/originais/01.jpg), os fios preto e branco chegam a J1. Na [foto 11](fotos/originais/11.jpg), o bloco preto tem marcação de fusível temporizado T2A 250V, compatível com a [série 392](https://www.littelfuse.com/products/fuses-overcurrent-protection/fuses/axial-radial-thru-hole-fuses/te5-fuses/392). O disco amarelo de inscrição TVR 10511 corresponde à [família de varistores TVR](https://www.thinking.com.tw/upload/productdesigntools2/files/de-Varistor-TVR%20Series.pdf). A peça com duas bobinas expostas e fita amarela perto da entrada provavelmente filtra ruído junto dos blocos cinza. As micrografias e as [dimensões do catálogo](https://datasheet.datasheetarchive.com/originals/crawler/europtronic.com/9397513deee6a11db9c4964979c6d17c.pdf#page=4) associam o bloco maior a 330 nF e o menor a 100 nF, ambos de classe X2.

**2. Retificação.** O corpo preto estreito entre a bobina do filtro e o capacitor menor é [XBR1](index.html#XBR1). O proprietário informou quatro terminais e o sufixo 406. Na [foto 15](fotos/originais/15.jpg), as duas trilhas largas vindas do filtro chegam ao par central de quatro soldas. A forma e o passo aproximado de 5,2 mm favorecem uma ponte retificadora. [GBL406](https://www.diodes.com/datasheet/download/GBL406-GBL408.pdf#page=4) e [GBU406](https://www.diodes.com/datasheet/download/GBU406.pdf) são candidatos. Uma ponte inverte o percurso da corrente a cada semiciclo para manter a mesma polaridade na saída. Uma senoide de 110 V eficazes tem cerca de 155,6 V de pico antes das quedas nos diodos.

**3. Armazenamento.** O CapXon maior é de [68 µF / 400 V](fotos/originais/13.jpg). O menor é de 33 µF / 400 V conforme a leitura do proprietário. Os 400 V são a tensão nominal de cada peça. A associação ainda não foi verificada. Se estivessem em paralelo, seriam 101 µF. No [ensaio A](simulacoes/entrada.cir), com 68 µF e carga fictícia de 1 kΩ, o barramento atingiu 153,52 V de pico e 146,23 V de média.

**4. Chaveamento.** O transformador central [T1](index.html#T1) traz a inscrição **ATQ27 / 455 / 2223 M**. O proprietário confirmou os três fios e suas soldas no verso. As posições de saída seguem a orientação da [foto 1](fotos/originais/01.jpg), com a entrada da rede à direita.

| Saída de T1 | Fio | Solda no verso | Foto |
| --- | --- | --- | --- |
| Inferior | Dourado (amarelo) | [T1_YELLOW](index.html#T1_YELLOW) · S24 | [20](fotos/originais/20.jpg) |
| Superior | Branco | [T1_WHITE](index.html#T1_WHITE) · S33 | [22](fotos/originais/22.jpg) |
| Superior | Preto | [T1_BLACK](index.html#T1_BLACK) · S32 | [22](fotos/originais/22.jpg) |

A [ficha encontrada para o ATQ27-455](revisao09/README.md#t1-e-a-retificação-no-retorno) indica um secundário nos fios claro e preto e uma saída de folha de cobre compatível com o amarelo. O proprietário informou que a [gota azul no verso](index.html#XG1) cobre os três terminais da [peça preta colada a T1](index.html#XQ1). A aba metálica, a posição e a proximidade de R20 (R470, 0,47 Ω) e de U4 favorecem a hipótese de chave do primário. M13 e M14 indicam o [SemiHow HCI70R600](https://www.semihow.com/admin/product2/down.php?prdcode=2401120082&no=1), um MOSFET de 700 V em TO-262. O prefixo está parcialmente legível e as ilhas sob a resina continuam ocultas. A [foto 18](fotos/originais/18.jpg) permite ler uP9307PSAA em U4. A [micrografia M01](index.html#M01) mostra também DFCG000.01 e 2210. Um [registro comercial de 26/05/2025](https://www.volza.com/p/pwm-controller/hsn-code-8542/export-data/) lista o uP9307PSAA como controlador PWM. Não foi localizada uma ficha primária de pinagem. A [foto 20](fotos/originais/20.jpg) documenta U4, a gota, R20, D1 e o local vazio D2.

A arquitetura provável é [flyback](https://www.ti.com/document-viewer/lit/html/SSZTCW6). Enquanto a chave conduz, cresce a energia no campo magnético. Quando ela abre, o secundário entrega energia através de um retificador. A [ficha da Semitel](https://www.semitelint.com/download_detail_74e1jUltPYLMrhzK6ECpi3re4poKWQueoWqFWS6Z4BA#page=3) indica 31 espiras no primário, 4 no secundário e 3 no auxiliar. R37 e R38 trazem 2613, ou 261 kΩ cada. A ligação aparente em paralelo com C2 pode integrar uma rede que limita transientes. Faltam os valores de C2, C31, C35 e C36 e as ligações completas dos diodos.

**5. Saída principal e realimentação.** D6 mostra 10T100 em [M03](index.html#M03). Os dois eletrolíticos de 330 µF / 35 V perto de T1 são compatíveis com filtragem dos 22 V. No [estudo do fio preto](revisao09/simulacao/retorno/README.md), o modelo de D6 e a velocidade da chave têm grande efeito sobre os pulsos. Com a mesma chave de capacitância variável, o pico muda de 89,85 V para 114,43 V ao refinar o cálculo. Os resultados não identificam D6 nem confirmam a hipótese de D11 como supressor.

A marcação de U8 corresponde ao [optoacoplador Lite-On LTV-1008](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/lite-on/6E/1F/LTV-10XX-G_series__Rev.K.pdf#page=3). U7 é provavelmente uma [referência ajustável TL432AI](https://www.ti.com/lit/ds/symlink/tl431.pdf#page=44). Ela poderia controlar a corrente do LED de U8, que transmitiria ao primário um sinal óptico de erro para ajustar a energia por ciclo. A função e a classe de segurança do disco azul C17 continuam abertas. Ele é uma peça diferente da gota azul do verso.

**6. Elevação para PoE.** A [foto 16](fotos/originais/16.jpg) e a [micrografia M05](index.html#M05) confirmam LM5121 e MH em PU1. A marca e os 20 terminais correspondem ao [controlador elevador síncrono da Texas Instruments](https://www.ti.com/lit/ds/symlink/lm5121.pdf#page=3). PQ16, PQ17, PQ9 e o bloco 121 são compatíveis com a aplicação típica. PR22 e PR78 trazem R060 e, caso estejam em paralelo, equivalem a 30 mΩ. O [guia do esquema](esquema/LEIA-ME.md) mapeia as pistas em torno dos pinos de PU1. O valor de 120 µH para a peça 121 é uma hipótese. PC5 e PC64 indicam 18 µF / 63 V cada. As trilhas ocultas impedem afirmar se PU1 recebe exatamente o mesmo nó de 22 V do conector.

**7. Chicotes.** Na [foto 12](fotos/originais/12.jpg), o conector oblíquo traz 22 V e o reto, 54 V. Uma [desmontagem independente do UDR](https://elmoret.substack.com/p/ubiquiti-ultimate-dream-router-teardown) associa a primeira tensão à eletrônica do roteador e a segunda ao PoE. A [ficha da Ubiquiti](https://techspecs.ui.com/unifi/cloud-gateways/udr) informa entrada 100–240 V CA, 50/60 Hz, fonte interna de 50 W e duas portas PoE. Esses dados do equipamento não definem a corrente disponível em cada chicote. Cor, ordem, polaridade e eventual sinal auxiliar nos quatro fios não foram confirmados.

### Novos detalhes do verso

As [fotos 21](fotos/originais/21.jpg), [22](fotos/originais/22.jpg) e [23](fotos/originais/23.jpg) detalham os circuitos do primário e do secundário. R1 traz R30, que indica 0,30 Ω. D9 traz A7 e D11 traz DX. Em [M04](index.html#M04), D11 exibe o mesmo emblema de D6. O código DX aparece nos catálogos da [Good-Ark](https://www.goodark.com/specification/SMBJ10A%20thru%20SMBJ220CA.pdf#page=2) e da [Liown](https://www.liownsemi.com/upload/file/contents/2025/07/68672971251c3.pdf#page=2) para o supressor bidirecional SMBJ90CA. O modelo e o fabricante da peça na placa permanecem incertos. Nos [ensaios do fio preto](revisao09/simulacao/retorno/README.md), a tensão sobre D6 depende dos modelos de XQ1 e do retificador, das capacitâncias e da precisão de cálculo. As sete peças XSM1 a XSM7 ficam ao lado de U4 e U9. Seus designadores estão encobertos ou ilegíveis.

### O que conferir nas filmagens

No [mapa](index.html#videos), os botões de tempo pausam as prévias em sete pontos. As quatro filmagens completas incluem áudio. Os três arquivos MOV preservam os fluxos de imagem e som da câmera, sem os metadados de localização e do aparelho.

| Filmagem | Instante | O que se vê |
| --- | --- | --- |
| [IMG_9554](fotos/filmagens/IMG_9554.mov) | 10,8 s | [XQ1](index.html#XQ1) tem uma aba prateada junto à fita amarela de T1. A peça fina [XBR1](index.html#XBR1) fica do outro lado de XC2, junto à bobina do filtro. A face com o código completo não fica legível. |
| [WhatsApp](fotos/originais/WhatsApp_170105.mp4) | 12,7 a 23,6 s | A câmera passa da cobertura azul, R20 e U4 para U8, D6 e a região de PU1. A cobertura impede ver as três soldas de XQ1. |
| [WhatsApp](fotos/originais/WhatsApp_170105.mp4) | 30,6 s | As duas trilhas largas do filtro chegam às soldas centrais da fileira de quatro atribuída a XBR1. Também aparecem R72 e R73 com a marca 105, correspondente a 1 MΩ em cada peça. |
| [IMG_9553](fotos/filmagens/IMG_9553.mov) | 6,2 s | Os conectores de saída ficam junto ao bloco 121. A marca de 22 V é visível no conector oblíquo. |
| [IMG_9556](fotos/filmagens/IMG_9556.mov) | 10,8 s | A vista superior mostra o número 33 na borda de XC2 e ajuda a localizar a fileira de quatro terminais em relação ao filtro. |

## Três experiências virtuais da revisão anterior

- **Filtragem.** Selecione 33, 68 e 101 µF no [laboratório](simulacoes/laboratorio.html) e compare a ondulação entre os picos da rede. O navegador mostra dados calculados pelo LTspice.
- **Elevação.** Troque o ciclo de trabalho de 55% para 59,26% e alterne entre diodo e retificação síncrona. No modelo síncrono em malha aberta a média muda de 48,62 V para 53,64 V.
- **Carga.** Em uma cópia de [conjunto.cir](simulacoes/conjunto.cir), aumente R54 de 180 Ω para 270 Ω e compare as médias do arquivo de resultados. A versão original usa um flyback idealizado, controle matemático fictício e elevador com diodo. Ela produziu 22,04 V e 53,38 V com os capacitores pré-carregados. Esses valores dependem dos parâmetros escolhidos.

Há [instruções e resultados dos quatro circuitos](simulacoes/LEIA-ME.md). As simulações não reproduzem partida, proteção, saturação, temperatura, isolamento ou a malha real do LM5121. A análise não estabelece falha ou segurança de reutilização de nenhuma peça.

## Atalhos no Linux

Na raiz do projeto, use [`./dm`](dm) para ver os comandos. O script procura os programas primeiro em `.local/bin` e `.venv/bin` e depois no PATH. Os aplicativos e as bibliotecas instalados localmente ficam fora do Git.

| Comando | Ação |
| --- | --- |
| `./dm mapa`, `./dm 3d`, `./dm laboratorio` | Abre o mapa fotográfico, o visualizador R09 ou o laboratório no navegador padrão. |
| `./dm inspecao`, `./dm 3d07` | Regenera o HTML da R09 ou abre o caderno do visualizador anterior. |
| `./dm esquema`, `./dm placa` | Abre o esquema ou a placa no KiCad. Use **Alt + 3** no editor da placa para ver os volumes. |
| `./dm modelo`, `./dm simular` | Abre o conjunto no Blender ou o modelo comutado no LTspice. |
| `./dm conferir`, `./dm cad estudio` | Confere os arquivos da R09 ou regenera o CAD, os modelos 3D e as imagens. |
| `./dm mecanica`, `./dm step --conferir` | Abre a montagem STEP no FreeCAD ou confere os sólidos e os limites das peças. |
| `./dm retorno` | Compara XQ1, D6 e a hipótese de D11 sobre o fio preto de T1. |
| `./dm micro` | Executa os 19 ensaios ligados aos capacitores X2 e ao provável MOSFET de M11 a M14. |
| `./dm fabricante --instalar` | Instala os modelos locais de TL431 e LM5121 e calcula os 16 ensaios complementares do ngspice. |
| `./dm bancada --lt` | Executa os experimentos da R09 e compara os dois simuladores. |
| `./dm dados-spice` | Empacota os 12 experimentos, incluindo as curvas brutas, depois da comparação. |
| `./dm ensaios`, `./dm variacoes` | Executa os quatro ensaios e atualiza as curvas. O segundo comando também recalcula os 13 cenários do laboratório. |
| `./dm gerar` | Regenera os arquivos KiCad, o inventário, os mapas e o PDF. Salve à parte as edições manuais nesses arquivos antes de executá-lo. |
| `./dm documentario`, `./dm documentario --sala` | Abre o filme de 20 minutos ou a versão com busca e troca de gráficos por idioma. |
| `./dm documentario --kit`, `./dm documentario --verificar` | Abre o kit para o YouTube ou verifica as somas SHA-256 desta edição. |
| `./dm documentario --montar`, `./dm documentario --auditar` | [Renderiza o documentário](documentario/README.md) ou confere as duas versões, os capítulos, as legendas e o áudio. |
| `./dm filme --previa` | Gera o vídeo de apresentação de 45 segundos. |
| `./dm assistir`, `./dm assistir --legendado`, `./dm assistir --previa` | Abre o filme com legenda selecionável, a versão com texto fixo ou a prévia de 45 segundos. Se o arquivo não estiver disponível, abre a página de download. |
| `./dm downloads` | Confere o SHA-256 dos downloads presentes em `resultados` usando o [manifesto da revisão](revisao09/SHA256SUMS.txt). Com `--pasta` escolha outra pasta e com `--todos` exija os 24 arquivos. |
| `./dm caixa`, `./dm resultados` | Abre a pasta `_InBOX` ou a pasta `resultados` no gerenciador de arquivos. |
| `./dm filme`, `./dm filme --verificar` | [Monta o filme da R09](revisao09/filme/README.md) ou confere os dois MP4 em `resultados/`. |
| `./dm video` | Renderiza o vídeo anterior em `.local/video/Fonte_UDR.mp4` com as oito falas WAV existentes e atualiza a legenda e a faixa de áudio combinada. |

A configuração testada no Ubuntu 24.04 usa KiCad 10.0.9, Blender 5.3.1, FreeCAD 26.3.0, LTspice 26.2.1.3 via Wine 11, ngspice 42, FFmpeg e Python 3.11 com as [dependências do projeto](requirements.txt) e [da revisão 09](revisao09/requirements.txt). A instalação do Manim exige Cairo, Pango e pkg-config. Para os ensaios, o comando `ltspice` deve aceitar arquivos locais e o modo `-b`. O executor vem dos módulos `kicad` e `spice` do [kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills), instalados em `plugins/kicad-happy/skills/`. Na versão anterior, a voz Microsoft Maria requer Windows para gravar novas falas. O filme da R09 usa uma locução própria gerada localmente com Kokoro e gravada em [FLAC](revisao09/filme/narracao.flac).

## Arquivos e ferramentas no Windows

- KiCad 10.0.9 em `.local/KiCad` e LTspice 26.2.1.3 na pasta de programas do usuário. O [kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9) 3.0.2 tem módulos locais de KiCad, simulação, componentes, fichas técnicas e compatibilidade eletromagnética. O executor SPICE foi usado nos ensaios.
- O ambiente Python 3.11 em `.venv` contém spicelib 1.6.4 e NumPy 2.4.6. Para repetir os ensaios, use `.\simulacoes\executar.ps1 -Variacoes` na pasta do projeto. O [vídeo](video/Fonte_UDR.mp4) usa os dados de A e C. [O script de renderização](video/renderizar.ps1) usa Manim CE 0.18.1, FFmpeg e a voz sintética Microsoft Maria em português. A [legenda](video/Fonte_UDR.srt) está também no MP4.
- O repositório inclui as 23 fotos, 14 micrografias, quatro filmagens, quatro prévias silenciosas, vídeo narrado, legendas, locução em WAV e arquivos de renderização. Instaladores, ambientes locais e caches das ferramentas ficam fora do projeto publicado.
- Os [resultados do LTspice em ZIP](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-07/Resultados-LTspice.zip) incluem as formas de onda, os bancos de medidas, os registros e as entradas dos ensaios. Os caminhos de trabalho foram removidos dos títulos e das referências locais. Extraia o ZIP em uma pasta separada para preservar suas simulações.
