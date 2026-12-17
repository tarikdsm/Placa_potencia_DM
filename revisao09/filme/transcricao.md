# Por dentro da fonte do UniFi Dream Router

## 00:00 · O terceiro fio

Já reparou nesses dois fios, lá em cima? Um é branco. O outro é preto.

Agora olha aqui embaixo. Quase escondido na cola, sai um terceiro fio, dourado.

Se o branco e o preto já formam um par, pra que serve o amarelo?

A pista mais forte é uma tira de cobre de apenas seis milímetros de largura.

Esta é a fonte do UniFi Dream Router. De um lado, entram dois fios da tomada.

Do outro, aparecem dois chicotes, marcados com 22 V e 54 V.

Vamos seguir a energia pela placa, abrir o transformador por camadas.

E ver o que acontece quando o roteador pede mais corrente de repente.

Tudo o que você vai ver acontece no computador. A placa real trabalha com a tensão da rede.

Mesmo fora da tomada, os capacitores podem guardar uma carga perigosa. Não toque nos terminais.

## 00:55 · As pistas nas duas faces

Vamos começar com a placa de verdade. Na frente, o volume das peças chama a atenção.

Mas é quando a gente vira a placa que os caminhos começam a aparecer.

Veja este furo e as duas soldas ao lado. Eles aparecem em várias fotografias.

Alinhando os mesmos pontos, dá pra ver onde uma trilha continua em outra foto.

Aí entra o microscópio. Esse retângulo preto mede poucos milímetros.

De perto, dá pra ler LM5121. Esse código vai explicar a segunda saída.

Cruzando as imagens, chegamos a 106 componentes montados e várias posições vazias.

Aqui, um traço contínuo acompanha o cobre visível. O pontilhado é um caminho proposto.

Onde a resina esconde as soldas, uma foto não consegue resolver a ligação.

Com esse mapa em mãos, vamos voltar à entrada. A energia chega por aqui.

## 01:50 · Antes da ponte

Os dois fios da tomada entram neste conector. Vamos acompanhar primeiro o fio preto.

A trilha vai até o fusível. A letra T indica que ele é temporizado.

Isso importa porque, ao ligar a fonte, os capacitores podem pedir muita corrente por um instante.

Já o disco amarelo está ligado de um lado ao outro da entrada.

Pela marcação, é um varistor. Num surto de tensão, ele passa a conduzir mais corrente.

Ao fazer isso, ajuda a limitar o pico que chegaria às próximas peças.

Logo depois, repare nestas duas bobinas. Cada fio passa por uma delas.

Com a corrente normal de ida e volta, os campos tendem a se cancelar no núcleo.

Agora imagine um ruído que aparece no mesmo sentido nos dois fios.

Os campos se somam. O filtro oferece mais oposição a esse ruído.

Os dois blocos cinza são capacitores de classe X2. Eles filtram o ruído entre os dois fios.

O maior tem 330 nF. Do outro lado das bobinas, o menor tem 100.

Até aqui, a tensão ainda é alternada. A próxima peça muda o caminho da corrente.

## 03:00 · Quatro diodos, uma polaridade

Espremida entre a bobina e os capacitores, tem uma peça preta com quatro terminais.

Duas trilhas chegam aos pinos do meio. As extremidades seguem para os capacitores.

Essa disposição combina com uma ponte retificadora. Vamos abri-la no desenho.

Quando o fio de cima está mais positivo, a corrente atravessa este par de diodos.

Meio ciclo depois, a tensão se inverte. Agora o outro par conduz.

Percebeu o detalhe? Na carga, a corrente continua no mesmo sentido.

Numa rede de 60 Hz, aparecem 120 picos por segundo depois da ponte.

Os 127 V da tomada são um valor eficaz. O pico da senoide chega perto de 180 V.

Quando a tensão sobe o suficiente, os diodos conduzem e os capacitores recebem carga.

Entre um pico e outro, eles sustentam o circuito enquanto a tensão cai.

O maior tem 68 µF. O menor foi identificado como 33.

Se estiverem em paralelo, as capacitâncias se somam. O total dá 101 µF.

Na simulação com 30 W, isso reduz a oscilação de 18 V para pouco mais de 12.

E é por isso que tirar o plugue não faz a tensão desaparecer imediatamente.

## 04:21 · A chave e o campo

Agora temos uma tensão contínua alta e precisamos de uma saída de apenas 22 V.

Ligar essa tensão contínua direto num enrolamento não daria uma transferência contínua de energia.

A pista está nesta peça encostada no transformador, com uma aba metálica no alto.

Virando a placa, os três terminais ficam justamente debaixo da gota azul.

Duas fotos ao microscópio revelam o final do código dessa peça.

A inscrição e o formato da aba apontam para um MOSFET de 700 V.

Ele funciona como uma chave eletrônica. Esse arranjo é conhecido como flyback.

Quando a chave fecha, a corrente no primário começa a subir, formando uma rampa.

O campo magnético ganha energia. Do outro lado, o diodo está bloqueado.

Quando a chave abre, a polaridade nos enrolamentos se inverte.

Agora o diodo conduz e a energia armazenada chega à saída.

No modelo, repetimos esse ciclo 65 mil vezes por segundo.

É uma frequência escolhida para o ensaio. A frequência da placa real ainda é desconhecida.

## 05:29 · O que há dentro do ATQ27

A fita amarela guarda uma pista importante. Repare nas duas primeiras linhas.

ATQ27. 455. A combinação leva a uma ficha da Semitel.

O desenho do fabricante tem o mesmo espaçamento entre os pinos e as mesmas três saídas por fios.

Vamos tirar a fita e separar as partes do núcleo. As cores aqui servem pra distinguir as camadas.

Primeiro, dezesseis voltas de fio de cobre. Cada volta completa é uma espira.

Por cima vêm quatro espiras de um segundo enrolamento, com fio mais grosso.

Depois aparecem mais quinze espiras. Elas continuam aquele primeiro enrolamento.

A emenda fica no pino quatro, que é encurtado. Por isso a gente vê esse espaço nas soldas.

Dezesseis mais quinze. São 31 espiras no primário.

Por fora, mais três espiras formam um enrolamento auxiliar.

A relação entre o primário e o secundário é de 31 para quatro.

Isso dá 7,75 para um. A relação vale para a tensão induzida em cada instante.

Já a tensão média na saída também depende dos pulsos, da carga e do controle.

Falta uma camada. Ela é fina, tem uma abertura e só um fio sai dela.

## 06:46 · Por que há três fios

Essa faixa é uma folha de cobre. Na ficha, ela tem seis milímetros de largura.

Uma folha assim pode ajudar a desviar correntes de ruído que passariam entre os enrolamentos.

A saída fica próxima do pino cinco. É ali que aparece o fio dourado na foto.

Do outro lado, dá pra seguir a solda marcada em amarelo até a região de retorno do primário.

Tudo aponta para uma conexão da blindagem. Isso explica por que esse fio sai sozinho.

Os dois de cima têm outra função. São as pontas do secundário de quatro espiras.

O condutor claro é a ponta A. O de capa preta é a ponta B.

Estes pontinhos no diagrama indicam quais extremidades mudam de polaridade juntas.

No circuito proposto, o branco segue para o positivo. O diodo fica no caminho de volta.

Com a chave ligada, o preto sobe para cerca de 43 V em relação ao retorno do secundário, neste ensaio.

Na transferência, ele desce um pouco abaixo de zero. É quando o diodo conduz.

A cor preta pode sugerir um retorno fixo. Olhando a curva, dá pra ver por que isso seria um engano.

## 07:58 · A energia que escapa

Há um detalhe que o transformador ideal deixa de fora dessa história.

Parte do campo criado pelo primário não atravessa todas as espiras do secundário.

Chamamos esse efeito de dispersão. Quando a chave abre, surge um pico de tensão.

É aqui que entram o diodo, o capacitor e estes dois resistores do lado de trás.

O diodo oferece um caminho para a corrente, o capacitor recebe carga,

e os resistores dissipam parte da energia em calor. É a função provável desse conjunto.

A ficha traz o teste de cinco transformadores. A dispersão média ficou em 3,34 µH.

O limite da especificação é bem maior, 25 µH.

Veja o que muda quando trocamos só esse parâmetro, mantendo a entrada em 127 V.

O pico calculado no dreno salta de 436 para 656 V.

As saídas continuam quase iguais. Quem sente a diferença é a chave.

## 09:00 · Como a fonte se corrige

E aquelas três espiras auxiliares? Elas ajudam a manter o controle funcionando.

Cada pulso recarrega um pequeno capacitor por este diodo, ao lado do transformador.

No nosso modelo, aparecem cerca de 16,5 V para alimentar o circuito do primário.

Mas como ele sabe se os 22 V da saída estão certos, lá do outro lado?

Olha a faixa livre de cobre. Ela ajuda a separar dois domínios elétricos.

Bem no meio está uma peça de quatro terminais. É um optoacoplador.

De um lado, há um emissor de luz. No outro, um transistor que reage a essa luz.

Perto dele, este componente de três pinos é compatível com uma referência ajustável.

Uma fração da tensão de saída chega até ela. Se a saída sobe, a corrente no emissor pode aumentar.

Mais luz muda o sinal que o controlador recebe. Ele reduz a energia dos pulsos seguintes.

Se a carga aumenta e a tensão cai, o controle faz o movimento contrário.

Essa é a ideia da realimentação. Os ganhos usados aqui são uma aproximação.

## 10:07 · De 22 para 54 volts

A saída se divide em dois caminhos na reconstrução. Um passa pelo filtro e vai para o conector inclinado.

O outro alimenta uma segunda etapa, que eleva a tensão para 54 V.

É a tensão associada ao PoE, que leva energia pelo próprio cabo de rede.

O controle das portas fica no roteador. Aqui estamos olhando a fonte que as alimenta.

Lembra daquele código lido no microscópio? O LM5121 controla um elevador síncrono.

Na frente da placa, encontramos três transistores e um bloco cinza marcado 121.

Pela aplicação do fabricante, a primeira chave pode desconectar a entrada desse estágio.

As outras duas se revezam em torno do indutor, aqui no meio.

No primeiro intervalo, a chave de baixo conduz. A corrente cresce no indutor.

Enquanto isso, os capacitores de saída continuam entregando energia à carga.

Quando a chave de baixo abre, a corrente do indutor precisa continuar circulando.

A tensão nesse ponto sobe. A chave de cima conduz, e a energia chega à saída.

A contribuição do indutor se soma à da entrada. Assim, a saída pode passar dos 22 V.

Entre os dois comandos há uma pausa curta. Ela evita que as duas chaves conduzam juntas.

## 11:27 · O que os números revelam

Dá pra prever o tempo de cada intervalo antes mesmo de abrir o simulador.

Num elevador ideal em condução contínua, usamos um menos a tensão de entrada dividida pela saída.

Para elevar 22 V até 54, a chave de baixo conduz por cerca de 59% do período.

No ensaio, cada ciclo dura quatro microssegundos. A corrente sobe e desce, formando esse triângulo.

Interpretamos a marca 121 como 120 µH.

Com esse valor, a conta prevê uma variação de pouco mais de quatro décimos de ampère.

E como o controlador acompanha essa corrente? Repare nestes dois resistores iguais.

Cada um vale 60 mΩ. Em paralelo, eles equivalem a 30 mΩ.

Duas pistas finas levam a pequena diferença de tensão até o controlador.

O limiar típico da ficha é de 75 mV. Dividindo pela resistência, chegamos a 2,5 A.

Esse é um limite estimado de pico no indutor. A corrente disponível no conector é outra grandeza.

## 12:36 · Um teste com a carga

Vamos ver os dois estágios trabalhando juntos. Começamos com os capacitores já carregados.

Na saída de 22 V, colocamos uma carga de 44 Ω. Na de 54 V, usamos 180 Ω.

Agora entra mais um resistor em paralelo. A corrente pedida sobe de 0,3 para 0,5 A.

Repare na queda. Antes de o controle reagir, os capacitores cobrem a diferença.

A saída chega a 52,85 V e depois volta a subir.

A mudança também aparece na saída de 22 V. O elevador está pedindo mais energia ao primeiro estágio.

Nos dois últimos milissegundos, a primeira saída fica em 21,96 V, em média.

A outra chega a 53,97 V. Repetimos a experiência em dois simuladores.

Os dois chegaram a resultados muito próximos. Isso ajuda a conferir as contas.

Mas os dois também usam as mesmas hipóteses sobre o transformador e os controles.

Com o modelo do fabricante, o mínimo quase coincide. A recuperação já é diferente.

Pra saber como a placa real responde a essa mudança, ainda faltam medições.

## 13:54 · O que ficou em aberto

Vamos juntar tudo de novo. Agora dá pra reconhecer o caminho inteiro da energia.

O filtro recebe a rede, a ponte retifica e os capacitores sustentam o barramento.

O transformador transfere energia por pulsos. A luz leva de volta a informação sobre a saída.

E o elevador cria o segundo nível de tensão para a alimentação pela rede.

O desenho reúne 119 posições. Em 13 terminais, a ligação ficou em aberto.

Oito deles estão em peças montadas. Uma das dúvidas é a pinagem deste controlador.

Na chave, temos uma pista sobre a ordem dos pinos. Mas a resina ainda esconde as ligações.

Já o terceiro fio, lá do começo, ganhou uma explicação. Ele provavelmente liga a folha de cobre ao primário.

Os outros dois formam o par que entrega energia. E o preto, como vimos, muda de tensão a cada ciclo.

Na descrição, você encontra o modelo em três dimensões, o esquema e as curvas pra explorar cada etapa.
