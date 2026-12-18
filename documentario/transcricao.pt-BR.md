# A fonte do UniFi Dream Router

## 00:00 · De onde vêm os 54 V?

Olha o que está escrito aqui. 22 V. E bem ao lado, 54.

Agora olha dentro do transformador. O secundário de potência só tem quatro espiras.

Um enrolamento. Duas tensões. De onde vem a mais alta?

Esta é a fonte do UniFi Dream Router. Ela cabe na palma da mão.

Duas portas do roteador podem alimentar outros aparelhos pelo próprio cabo de rede.

Imagine uma câmera ligando os LEDs infravermelhos à noite. De repente, ela pede mais potência.

Qual das duas tensões vai cair? Guarde seu palpite até o teste de carga.

Primeiro, vamos montar a placa peça por peça e seguir um pulso de energia até a saída.

Tudo aqui é virtual. A rede é perigosa. Mesmo fora da tomada, os capacitores podem reter carga.

Não toque nos terminais nem energize a placa. Vamos trabalhar só com imagens e simulações.

## 01:02 · Como reconstruir uma placa

Veja a borda deste capacitor enquanto a câmera se move. Ela parece deslizar sobre a placa.

Quanto mais alta a peça, maior o deslocamento. É a paralaxe.

Combinamos oito fotos com 59 quadros de vídeo. Os furos serviram de referência.

Cruzando os ângulos, reconstruímos a frente com mais de um milhão de pontos coloridos.

Olhe os buracos no metal brilhante. O reflexo muda de lugar e engana o algoritmo.

Para dar escala, adotamos uma placa de 100 por 75 mm.

Assim, o topo deste bloco fica a 14,3 mm. É mais baixo que no primeiro desenho.

Agora vire a placa. As soldas no verso mostram onde as pernas atravessam o laminado.

Alinhe duas fotos pelos mesmos furos. Uma trilha que sumia no reflexo volta a aparecer.

Mas aqui, a resina cobre três terminais. Mudar o ângulo não revela o que está embaixo.

Daqui em diante, observe os rótulos. Vamos separar o que aparece nas fotos das hipóteses.

## 02:08 · O que há sob as peças

Vamos construir a placa de baixo pra cima. Começamos com um suporte isolante.

Nas superfícies, o cobre forma pistas estreitas e áreas largas que distribuem corrente.

A camada verde é a máscara de solda. Nas ilhas, ela deixa o metal exposto.

Veja este furo minúsculo em corte. Uma parede metálica pode ligar as duas faces.

Resistores, diodos e circuitos integrados se apoiam diretamente nessas ilhas.

Numa montagem típica, um estêncil deposita pasta de solda. Uma máquina posiciona as peças.

No forno, a liga derrete e molha os contatos. Ao esfriar, forma a junta.

Já os pinos do transformador atravessam a placa. A solda abraça cada pino no verso.

Repare nos cordões de cola junto às peças altas. Eles ajudam a limitar o movimento.

Esta fileira de oito ilhas ficou vazia. Não sabemos que função teria o U9.

Contamos 106 componentes montados. A sequência de fábrica é desconhecida.

## 03:13 · Ruído na entrada

Vamos seguir a energia. O roteador aceita de 100 a 240 V em corrente alternada.

Uma das trilhas passa por este fusível. O microscópio revela um T antes dos dois ampères.

O T indica ação retardada. No primeiro instante, a recarga dos capacitores exige um pico de corrente.

O disco amarelo faz outra coisa. A inscrição parcial sugere um varistor.

Ele fica entre as linhas. Num surto de tensão, passa a conduzir mais e ajuda a limitar o pico.

Siga os dois caminhos até estas bobinas. Elas compartilham o mesmo núcleo.

Com a corrente indo por uma e voltando pela outra, os fluxos magnéticos tendem a se cancelar.

Agora acrescente o mesmo ruído nos dois fios, no mesmo sentido. Os fluxos se somam.

O componente oferece mais oposição a esse ruído. É o filtro de modo comum.

E o ruído entre um fio e outro? É aí que entram estes dois blocos cinza.

São capacitores X2. No maior, lemos 0,33 µF. No menor, 0,1.

Em alta frequência, eles oferecem um caminho curto para a corrente de ruído entre as linhas.

Dois resistores em série ajudam a descarregar a entrada. Os capacitores grandes ficam depois da ponte.

## 04:34 · Da tomada ao barramento

Espremida entre a bobina e os capacitores fica uma peça preta com quatro pinos.

Duas pistas chegam ao centro. As pontas vão ao barramento. Isso combina com uma ponte retificadora.

Vamos abrir a ponte no desenho. Neste semiciclo, a corrente passa por dois diodos.

Inverta a tensão de entrada. O outro par assume. Observe a seta na carga.

O sentido ali continua o mesmo. A 60 Hz, obtemos 120 picos por segundo.

E a altura? Os 127 V da tomada representam o valor eficaz da senoide.

Multiplique pela raiz de dois. O pico ideal chega a quase 180 V.

Lemos 68 µF no maior. O proprietário informou 33 para o menor.

Na ligação em paralelo proposta, o total é 101 µF.

Quando a tensão da ponte supera a dos capacitores, passa um pulso de recarga.

No intervalo entre os pulsos, a carga consome essa reserva. Daí a descida na curva.

Simulando 30 W, a capacitância extra reduz a ondulação de 18 para cerca de 12 V.

A 177 V, a reserva chega perto de 1,6 J. A energia cresce com o quadrado da tensão.

## 06:00 · A chave do flyback

Temos uma tensão contínua alta. Como chegar aos 22 V do outro lado?

Uma tensão constante no primário faria a corrente crescer até o núcleo saturar ou alguma proteção agir.

A solução está nesta aba de metal junto à fita amarela. Veja pelo microscópio.

O fim do código e o formato da aba sugerem um MOSFET de 700 V.

A porta funciona como o comando de uma chave. Uma tensão entre porta e fonte abre o canal.

A partida é uma das lacunas. Há um diodo e um resistor que podem alimentar o controle.

Já este resistor de 0,47 Ω pode converter a corrente da chave em tensão.

Feche a chave no modelo. A corrente no primário sobe em rampa. O campo magnético armazena energia.

Enquanto isso, a polaridade do secundário bloqueia o diodo. O capacitor sustenta a carga.

Abra a chave. A polaridade se inverte. Agora a corrente passa pelo diodo e recarrega o capacitor.

Neste exemplo, a corrente zera antes do próximo pulso. É a condução descontínua.

Se o pulso começa do zero, dobrar a corrente de pico quadruplica a energia armazenada, com a mesma indutância.

Esse é o flyback. No cálculo, escolhemos 65 kHz. A frequência real continua em aberto.

## 07:25 · Como T1 é enrolado

Volte à fita amarela. Há duas linhas que valem ouro. ATQ27. 455.

A ficha da Semitel mostra essa referência, os mesmos pinos e três fios saindo do corpo.

Vamos afastar a fita e as metades do núcleo. As cores distinguem as camadas nesta reconstrução.

No centro fica o carretel. Ele dá forma às bobinas e mantém os fios no lugar.

A primeira camada dá dezesseis voltas. Dois fios em paralelo fazem cada volta juntos.

Cada fio tem 0,4 mm de diâmetro. A dupla conta como uma espira por volta.

Vem a isolação. Por cima, o secundário dá apenas quatro voltas com fios mais grossos.

Agora o primário reaparece. São mais quinze espiras, ligadas em série com as primeiras dezesseis.

A emenda fica no pino quatro. Ele é mais curto. Isso explica a solda que parece faltar.

Resultado, o secundário fica entre duas partes do primário. Isso favorece o acoplamento magnético.

Divida 31 por quatro. A razão de espiras é 7,75 pra um.

Essa razão relaciona tensões induzidas no mesmo instante. Para prever a saída, precisamos também dos tempos.

Ainda há três espiras auxiliares. Elas ajudam a alimentar o controlador do primário.

Com um diodo e um pequeno capacitor, o circuito simulado fornece cerca de 16,5 V.

E os 100 kHz da ficha? É a frequência usada para medir a indutância.

## 09:03 · O preto não fica em zero

Conte os fios que saem do alto do transformador. Um branco, um preto. E este aqui embaixo?

O proprietário confirmou as três soldas. A do amarelo fica perto do retorno do primário.

A ficha mostra uma folha de cobre de 6 mm com uma única derivação perto do pino cinco.

Ela pode desviar correntes de ruído entre enrolamentos. Essa blindagem explicaria o fio amarelo.

Repare na abertura da folha. Fechar a volta criaria uma espira em curto.

Sobram o branco e o preto, as pontas das quatro espiras. O branco segue para o positivo no nosso desenho.

E o preto? A pista leva à aba deste diodo, o D6. A retificação parece ficar no retorno.

Estes pontos indicam as pontas que sobem juntas. Tome o retorno secundário como zero.

Com a chave fechada, o preto sobe para quase 43 V na simulação com 127 V.

Quando a chave abre, ele desce um pouco abaixo de zero. Aí o diodo conduz.

Siga a corrente pelo diodo, pelo fio preto e pelas quatro espiras, até o branco.

Aqui, o fio preto muda de tensão a cada ciclo. A cor sozinha não define a função de um fio.

## 10:22 · Um pico quase invisível

Nem todo o fluxo magnético do primário atravessa as espiras do secundário.

Essa parte aparece no circuito como indutância de dispersão. Ela também guarda energia.

No instante em que a chave abre, essa energia pode provocar um pico no dreno.

Veja o conjunto no verso. Um diodo, um capacitor e dois resistores sugerem um grampo de tensão.

O diodo conduz durante o pico. O capacitor recebe carga. Os resistores dissipam energia em calor.

Em cinco amostras da ficha, a dispersão média foi de 3,34 µH.

O limite da ficha é 25. Vamos comparar esses dois valores com a mesma entrada de 127 V.

No modelo de chave simples, o pico no dreno passa de 436 para 656 V.

A potência dissipada nos dois resistores sobe de meio watt para cerca de 1,7 W.

Incluindo uma capacitância que varia com a tensão, o segundo pico chega perto de 695 V.

Seria tentador chamar a diferença de margem de segurança. Faltam a peça exata e a forma de onda real.

## 11:36 · O que uma inscrição esconde

Do outro lado da placa, o D6 traz uma armadilha. Dá pra ler 10T100 com clareza.

Encontramos o mesmo código num catálogo. Só que os terminais ficam muito mais afastados.

Em seis fotos, a distância entre as soldas pequenas fica perto de 1,9 mm.

Isso favorece outra família de encapsulamentos. A tensão máxima da peça continua desconhecida.

Ao lado, o D11 tem a marca DX. Pode ser um supressor de picos. Como testar a ideia?

Primeiro, retiramos esse ramo no simulador e usamos uma entrada de 230 V.

Com passos de até 40 ns, o pico no preto ficou perto de 90 V neste cenário.

Refinando o passo e a tolerância, o pico passou de 114 V.

A diferença cabe num intervalo minúsculo. Um cálculo grosseiro pode perder o topo do pulso.

Agora inclua um supressor hipotético de 100 V. O pico cai para cerca de 108 V.

Mudar o modelo muda a conclusão sobre o diodo. Mesmo assim, a saída continua perto de 22 V.

## 12:47 · A luz que regula os 22 V

Como é que o primário sabe quando parar? Repare nesta faixa sem cobre.

Ela separa o lado ligado à rede do lado da saída. Cada lado tem seu próprio zero.

Este disco azul parece ligar os dois lados por capacitância. A classe de segurança está ilegível.

Mas o sinal de controle pode cruzar a barreira como luz. Veja o U8.

Dentro de um optoacoplador, um LED ilumina um transistor. Mais luz altera a corrente que ele conduz.

Quem regula a luz? Dois resistores separam uma pequena fração da tensão de saída.

O código do U7 combina com uma referência ajustável de cerca de 2,5 V.

Se a saída sobe, a corrente no LED aumenta no modelo. O controle reduz a energia dos próximos pulsos.

Quando a carga puxa a tensão pra baixo, acontece o inverso. É a realimentação negativa.

Mas de onde sai a amostra? Antes ou depois deste pequeno indutor, o L7?

Ajustando os divisores, as duas versões dão quase 22 V. Veja como a ondulação na referência muda.

Só a média esconderia a diferença. Ainda falta descobrir o destino desta pista.

## 14:02 · A segunda fonte

Voltamos ao enigma da abertura. Os 22 V chegam a uma bifurcação.

Um ramo passa pelo filtro de saída e segue para o conector inclinado.

O outro chega perto deste circuito integrado. Vire a placa e leia o código.

LM5121. A ficha identifica um controlador de conversor elevador síncrono.

Aí está a segunda etapa. Ela explica os 54 V, compatíveis com a alimentação por Ethernet.

A fonte fornece energia. A detecção de um aparelho compatível com PoE cabe ao circuito das portas.

Na frente, três MOSFETs cercam este bloco cinza. Só dois têm a mesma inscrição.

O diferente tem uma função provável. Ele pode desconectar a entrada do elevador.

Vire um deles no modelo. A aba do dreno se estende por baixo do corpo.

Agora acompanhe o par. A chave inferior conduz. A corrente cresce no indutor.

Nesse intervalo, os capacitores da saída alimentam sozinhos a carga de 54 V.

Quando a chave inferior abre, a corrente precisa continuar. A tensão no nó sobe e a chave superior conduz.

A tensão do indutor se soma à da entrada. Assim, quatro espiras bastam para alimentar os dois ramos.

## 15:22 · Quatro microssegundos

Há um instante em que as duas chaves ficam desligadas. É o tempo morto.

Se as duas conduzissem juntas, abririam um caminho de baixa resistência pela saída.

E como acionar a chave de cima se a fonte dela se move? Com um pequeno capacitor flutuante.

Ele carrega quando o nó está baixo. Depois sobe com o nó, mantendo o comando acima da fonte.

Qual fração do ciclo cabe à chave inferior? Vamos supor condução contínua e perdas nulas.

Na subida da corrente, o indutor recebe 22 V. Na descida, a tensão se inverte e vale menos 32.

Para a corrente terminar onde começou, as duas áreas precisam se compensar.

A conta dá um menos 22 sobre 54. Cerca de 59% do ciclo.

A 250 kHz, cada ciclo dura quatro microssegundos no ensaio.

Interpretamos a marca 121 como 120 µH. É uma hipótese.

Multiplique a tensão pelo tempo de subida e divida pela indutância.

A variação prevista é 0,435 A. A simulação dá 0,443.

## 16:38 · Corrente e potência

Como o controlador enxerga essa corrente? Pelos dois resistores com a mesma marca.

Cada um vale 60 mΩ. Em paralelo, a resistência cai pela metade.

Duas pistas finas levam a diferença de tensão até as entradas de medida do controlador.

Por exemplo, um ampère em 30 mΩ produz 30 mV.

O limiar típico da ficha é 75 mV. Isso dá dois ampères e meio.

Cuidado com essa conta. Ela estima o pico no indutor. A corrente média na saída é bem menor.

Imagine meio ampère em 54 V. A potência na carga é 27 W.

Mesmo sem perdas, o ramo de 22 V precisa fornecer mais de um ampère para isso.

Antes de chegar ao conector, a corrente passa por outro filtro. As bobinas e os capacitores reduzem a ondulação.

Esses valores descrevem um exemplo de conversão. A potência disponível por porta tem limites próprios.

## 17:42 · Qual saída vai cair?

Lembra da câmera ligando a luz? Vamos imitar um aumento de carga no computador.

Usaremos resistores para representar o consumo total. Os capacitores começam carregados.

No primeiro ramo, 44 Ω. No segundo, 180.

Em um milissegundo e meio, entra outro resistor em paralelo. A resistência cai para 108 Ω.

A 54 V, a corrente pedida sobe de 0,3 para meio ampère.

Veja a queda. Antes da reação do controle, os capacitores precisam cobrir a diferença.

A tensão chega a 52,85 V. Agora veja a outra curva.

As duas caem. O elevador puxa mais corrente justamente do ramo de 22 V.

Os dois controles reagem. Nos últimos dois milissegundos, as médias voltam pra perto dos alvos.

Repetimos a conta em dois simuladores. Os mínimos diferem por menos de um milivolt.

Com o modelo do fabricante e a entrada fixa, o mínimo também fica perto. A recuperação muda.

Nesse último modelo, partindo com a saída descarregada, a tensão passa de 62 V.

É um resultado sensível às condições de partida. A resposta da placa real ainda precisa ser medida.

## 19:06 · A resposta em um pulso

Vamos remontar a fonte e seguir um último pulso. Comece na tomada.

O filtro atenua o ruído. A ponte retifica. Os capacitores sustentam o barramento.

A chave cria um campo no transformador. Quando ela abre, a energia chega às quatro espiras.

O diodo fecha o caminho de volta. A luz leva a informação no sentido contrário.

Um enrolamento alimenta os dois ramos. É o elevador que cria a segunda tensão.

Ainda há 13 terminais sem destino no desenho, inclusive três no controlador do primário.

Se você conhece a pinagem do U4, qual documento poderia resolver essa dúvida?

Na descrição você encontra as fotos, as curvas e o modelo. Agora é sua vez de explorar a placa.
