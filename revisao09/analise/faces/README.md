# Comparação fotográfica da frente e do verso

[Baixar o comparador offline](https://github.com/tarikdsm/Placa_potencia_DM/raw/refs/heads/main/revisao09/analise/Frente_e_verso.html) · [Placa para comparação no KiCad](../../kicad/UDR_09_Comparacao.kicad_pcb) · [Placa de referência](../../kicad/UDR_09.kicad_pcb) · [Estudo da revisão 09](../../README.md)

A diagonal na região da chave colada ao ATQ27 aponta para o terminal **XSM2.1**. Essa leitura muda a interpretação de um furo junto à gota azul. A revisão 09 havia colocado ali uma via do comando da chave. Uma segunda solução permite avaliar se a pista pertence à leitura de corrente. A ligação sob a cola continua desconhecida.

[![Comparador com o verso à esquerda, a frente à direita e duas faixas que terminam na região encoberta](previa.jpg)](https://github.com/tarikdsm/Placa_potencia_DM/raw/refs/heads/main/revisao09/analise/Frente_e_verso.html)

## Inspeção em dois minutos

1. Abra o [HTML](../Frente_e_verso.html) localmente ou rode `./dm faces`. O arquivo contém 13 vistas do verso, três da frente, as 14 micrografias e os cadastros da revisão 09. Abra o arquivo baixado em um navegador. O GitHub pode exibir apenas o código ou a opção de baixar.
2. Na vista inicial, arraste a linha branca para o lado direito. Observe a diagonal que parte da fileira de resistores em direção à letra **G**. Mova a linha para a esquerda e veja a faixa que se aproxima de **H** pelo outro lado da placa. Use **Misturar** e ajuste a transparência na barra inferior. Os furos devem permanecer aproximadamente no mesmo lugar.
3. Compare **Na foto**, **R09** e **Variante** com as teclas `1`, `2` e `3`. A tecla `F` esconde o desenho e as letras. As linhas contínuas indicam eixos guiados por fotografia, os traços longos assinalam construção manual e os pontos indicam a busca de caminho na grade. Cada face mostra a sua camada. As cores diferenciam as redes. Os planos de cobre ficam no KiCad.
4. Em **G**, marque **Medir a diagonal**. Alterne o verso entre 07, 08, 18, 20 e 21. Os pontos claros são centros de perfis de brilho e a linha pontilhada prolonga o ajuste. Use o botão de reinício para voltar à comparação inicial.
5. Busque `C23`, `XC5` ou `XQ1`. Abra as fotos M11 a M14 no painel do componente. Os identificadores `M11` a `M14` também funcionam diretamente no campo de busca. A figura do corpo é uma projeção sobre a placa. Em capacitores altos, a tampa fica deslocada por perspectiva.
6. Experimente `T1_WHITE`, `T1_BLACK` e `T1_YELLOW` para ver S33, S32 e S24. O proprietário confirmou a correspondência dos três fios com essas soldas. A função elétrica proposta para cada fio depende da interpretação do circuito.

A busca aceita as 119 referências, os 313 terminais, nomes de redes, identificadores de microscopia e as 42 marcas de solda. **S34** é apenas uma marca de borda. Nos modos de CAD, selecionar um terminal destaca a rede atribuída, quando houver. Os endereços locais aceitam sufixos como `#G`, `#H`, `#XSM2.1`, `#T1_BLACK` e `#M14`. A régua mede a distância entre dois pontos do plano. Use a roda ou a pinça para ampliar e arraste a foto para deslocar a vista.

## O que as fotos sustentam

O [cadastro](../../dados/inventario.csv) dá nomes locais aos três componentes pequenos à direita de U4 quando se olha o verso já espelhado. XSM1 fica perto de C38. Sua serigrafia começa possivelmente com `R7…` e o restante está encoberto. XSM2 é a peça escura do meio. A sigla G na imagem é uma **marca geométrica**, independente do nome da porta do MOSFET.

| Região | Observação e limite |
|---|---|
| A e B | Os dois furos ficam perto das extremidades externas de R58 e R59. A faixa da frente próxima de A se perde sob a montagem. A ligação dos dois terminais continua em aberto. |
| C e D | Na frente, uma faixa parte da região sob U4 e contorna D em direção a XC6. A proximidade de D com R34 não comprova uma junção. |
| E e F | As faixas perto de C38 e R34 estão próximas da inscrição da placa. F pode ser uma via. O reflexo impede confirmar a geometria do furo. |
| G | Anel no verso junto à gota. As fotos 08, 18 e 21 deram centros compatíveis. A faixa que chega a G se alinha melhor com XSM2.1 do que com XSM1.2. |
| H | Na frente, um trecho horizontal termina em uma curva até este furo. O verso corresponde à região de R21.1, junto a R20 marcado `R470`. O trecho de H até a ilha de R21.1 foi inferido. |
| I | A pista de R4.2 vai até o furo próximo à borda. A ligação de I a U4.6 permanece uma hipótese. |

Os [cinco eixos ópticos](leitura.json) podem ser consultados mesmo quando uma foto individual tem pouco contraste. O campo `fotos` lista também fotos oblíquas usadas na interpretação. As fotos 03 e 04 servem de apoio e não foram tratadas como tomadas de toda a placa.

### Alinhamento e erro local

A [foto 07](../../../fotos/originais/07.jpg) define as coordenadas do verso em uma placa de aproximadamente 100 × 75 mm. O [registro do verso](../registrar.py) combina pontos SIFT com uma homografia robusta para as outras doze fotos. O espelhamento está incorporado nas [matrizes](../../dados/registro.csv). A origem fica no canto superior esquerdo, olhando a frente. X cresce para a direita e Y para baixo.

Nas [fotos da frente](frente.csv), quatro furos de fixação definem a projeção. As [30 marcações em pixels](marcas.csv) são pontos de comparação separados desses quatro furos. A [tabela de centros](centros.csv) dá as coordenadas de cada marca após a transformação. Para uma letra, calculamos a mediana de X e a de Y em cada face e depois a distância entre as duas posições. O [quadro de referência](referencias.csv) adota o centro do verso quando disponível.

Os seis pares A, B, D, E, H e I tiveram diferença mediana de **0,156 mm** e máxima de **0,318 mm** em H. C só foi marcado na frente. F e G só foram marcados no verso. O botão **Centros** sobrepõe uma cruz nas marcações manuais da foto escolhida. A diferença local inclui a leitura do centro, a perspectiva, a distorção e as incertezas da projeção. Esses seis pares ficam na mesma região da placa e não definem uma tolerância geral.

### Medida da diagonal

Em cada uma das cinco fotos do verso, o [cálculo](medir.py) percorre 25 seções verticais igualmente espaçadas entre X = 15,15 e 16,35 mm. Uma faixa de busca inclinada a 45° foi escolhida pelo aspecto da trilha. O algoritmo procura o pico no canal vermelho perto de Y = X + 44,72 mm, verifica o contraste dos dois lados e toma o centro entre os cruzamentos a meia altura local. Ajusta uma reta de Theil–Sen aos pontos aceitos. A imagem é amostrada por transformação inversa e interpolação bilinear. A grade de cálculo é mais fina que o pixel da câmera.

| Verso | Perfis aceitos | Y projetado em X = 13,45 | Y junto a G em X = 16,70 | Brilho perto de XSM2 / XSM1 |
|---|---:|---:|---:|---:|
| [07](../../../fotos/originais/07.jpg) | 24 | 58,09 mm | 61,39 mm | 89 / 80 |
| [08](../../../fotos/originais/08.jpg) | 25 | 58,24 mm | 61,42 mm | 89 / 40 |
| [18](../../../fotos/originais/18.jpg) | 25 | 58,48 mm | 61,32 mm | 67 / 2 |
| [20](../../../fotos/originais/20.jpg) | 25 | 58,19 mm | 61,33 mm | 114 / 45 |
| [21](../../../fotos/originais/21.jpg) | 25 | 58,20 mm | 61,36 mm | 110 / 34 |

Esses [124 centros](eixos.csv) usam contraste mínimo de oito níveis. A última coluna compara a mediana no canal vermelho de duas janelas iguais. Ambas cobrem X de 13,41 a 13,57 mm. Em Y, uma cobre de 58,00 a 58,16 mm e a outra de 59,05 a 59,21 mm. As janelas comparam a máscara imediatamente depois dos terminais. Solda, reflexo e serigrafia também alteram o brilho.

A [análise de sensibilidade](diagonal.csv) repete o ajuste com quatro limites de contraste e três deslocamentos do corredor de busca, de −0,20 a +0,20 mm. Nas 60 combinações, o prolongamento em X = 13,45 mm ficou entre Y = 58,015 e 58,484 mm. Todas favorecem a altura de XSM2.1 (58,02 mm) sobre XSM1.2 (59,14 mm). A foto 18 é a mais próxima do limite entre as duas opções. Os ajustes reutilizam as mesmas imagens e o mesmo corredor aproximado. Um desvio brusco fora do trecho medido ainda é possível. O prolongamento não identifica a função da pista.

## Duas placas para o mesmo esquema

| Modelo | Segmentos | Guiados por foto | Manuais | Busca A* | Vias | Zonas |
|---|---:|---:|---:|---:|---:|---:|
| [R09](../../kicad/UDR_09.kicad_pcb) | 583 | 156 | 126 | 301 | 54 | 26 |
| [Variante](../../kicad/UDR_09_Comparacao.kicad_pcb) | 589 | 160 | 119 | 310 | 55 | 26 |

A R09 posiciona a via de `G_PRI` a 0,14 mm de G. A [variante](variacao.json) experimenta uma atribuição diferente. A diagonal vai de XSM2.1 até G no verso, sob a hipótese de que pertence a `CS_PRI`. A faixa visível na frente perto de H começa em X = 23,54 mm. Entre G, em X = 16,70 mm, e essa faixa há **6,84 mm escondidos**. A linha reta ali é uma hipótese, assim como a chegada no verso até R21.1. A porta `G_PRI` passa por uma nova rota calculada com uma restrição sobre a pequena janela escura ao lado de XSM1.2.

O comando `./dm placa --comparacao` abre a variante. As camadas gráficas `User.1`, `User.2` e `User.3` separam as faixas da frente, as faixas do verso e as marcas A a I. São anotações sem efeito elétrico. O [gerador](variacao.py) compara coordenadas, larguras e redes de todos os segmentos e vias, além dos contornos das zonas e das anotações. O KiCad 10 verifica cada configuração com o [mesmo esquema](../../kicad/UDR_09.kicad_sch) usando uma cópia de trabalho temporária. Os dois desenhos passaram no DRC e na comparação com o esquema sem itens desconectados no modelo.

Só os percursos das duas redes mencionadas mudam. Permanecem os mesmos 13 terminais em aberto. Sem uma visão da placa nua ou dados independentes de continuidade, as fotos não resolvem a passagem sob a cola nem fornecem a pinagem de U4. **Uso documental. Não fabricar nem energizar.**

## Reprodução

Na raiz do projeto com as [dependências da revisão](../../requirements.txt), KiCad 10, Chrome e Playwright, use os comandos abaixo.

```bash
./dm faces --conferir
./dm faces --gerar
./dm faces
./dm placa --comparacao
```

A conferência repete a medição em uma pasta temporária, verifica os dois arquivos de cobre, reconstrói o HTML em memória e testa o navegador sem rede. A geração atualiza as tabelas, a variante, o HTML e a captura usada neste guia. O [empacotador](gerar.py) remove os blocos de metadados pessoais dos JPEGs, confere a igualdade dos pixels decodificados e reutiliza as micrografias de consulta do [modelo 3D](../../3d/Inspecao_UDR.html). O [teste](validar.py) verifica as 30 projeções, os dois modos de comparação, a busca, os detalhes, a régua, a navegação por teclado e o uso com toque emulado.

Este complemento está em `main`. A edição [placa-09](https://github.com/tarikdsm/Placa_potencia_DM/releases/tag/placa-09) preserva a versão usada no filme.
