# Como distinguir os diodos junto ao fio preto

A medida que mais restringe **D6** é a distância entre as duas soldas pequenas. Nas seis fotos ela varia de **1,86 a 1,90 mm**. A geometria favorece um retificador da família TO-277. Em **D11**, a largura do corpo e a faixa de metal favorecem SMB (DO-214AA). As imagens ainda deixam em aberto o fabricante, os limites elétricos e a função de D11.

[Observações em CSV](diodos.csv) · [Cálculo em Python](diodos.py) · [Simulação com o fio preto](../simulacao/retorno/README.md) · [Voltar à reconstrução](../README.md#t1-e-a-retificação-no-retorno)

![Comparação por foto da largura e do comprimento das faces, do passo de D6 e da faixa de metal de D11 com os desenhos de catálogo](diodos.png)

## O que as inscrições permitem concluir

A [micrografia M03](../../fotos/originais/Dino-lite/Placa_2026-12-17_12-17-19_354181.png) mostra `10T100`. D6 tem duas conexões estreitas do mesmo lado e uma aba no lado oposto. Há três comparações úteis.

| Peça de referência | Coincidência | Divergência |
|---|---|---|
| [Blue Rocket LV10T100D, rev. F, pp. 4 e 5](https://datasheet.lcsc.com/datasheet/pdf/f24e8de6745b1fdced256556251f5d57.pdf?productCode=C328574#page=4) | O desenho de marcação traz `10T100`. | O TO-252 mede 6,45 a 6,75 mm de largura. Os dois terminais externos ficam a 4,43 a 4,73 mm um do outro. Ambos os valores são grandes demais para D6. |
| [Blue Rocket LV10T100E, rev. I, pp. 4 e 5](https://wiki.adom.inc/api/pages/adom/lv10t100e/files/docs/lv10t100e-datasheet.pdf?v=3c59b905f976.b1#page=4) | O TO-277 tem passo típico de 1,84 mm, dois ânodos e um cátodo comum na aba. | O código previsto nessa edição é `10TA0`. |
| [DIYI SL10T100, pp. 1 e 2](https://datasheet.lcsc.com/datasheet/pdf/79de421f737839b372625c6f3d1ddcd2.pdf?productCode=C2639944#page=1) | O desenho TO-277B traz corpo de 3,80 a 4,20 por 5,30 a 5,50 mm. A distância entre centros das duas ilhas sugeridas é 1,84 mm. | A [imagem do distribuidor](https://assets.lcsc.com/images/lcsc/900x900/20250824_DIYI-Elec-Tech-SL10T100_C2639944_front.jpg) mostra outro emblema, uma faixa e o prefixo `SL`. |

Um teste reduz a dependência da escala adotada. Dividindo o passo pela largura da face de D6 em cada foto, obtêm-se razões de **0,475 a 0,505**. Para o TO-252 citado, mesmo a menor razão geométrica é `4,43 / 6,75 ≈ 0,656`. Isso enfraquece muito essa identificação mesmo com a coincidência da inscrição. O chanfro e a paralaxe ainda afetam a comparação entre a face elevada e as soldas.

Em [M04](../../fotos/originais/Dino-lite/Placa_2026-12-17_12-17-30_346833.png), D11 traz `DX` e um emblema parecido com o de D6. A [tabela da Vishay](https://www.vishay.com/en/landingpage/tradeshows/diodes/esmppackages.html) dá larguras típicas de 2,67 mm para SMA, 3,60 mm para SMB e 5,90 mm para SMC. A mediana de 3,43 mm favorece SMB entre os três. Fica 0,05 mm abaixo da largura mínima do corpo no [desenho da Good-Ark, p. 5](https://www.goodark.com/specification/SMBJ10A%20thru%20SMBJ220CA.pdf#page=5). A face superior pode ser menor que o corpo completo.

A [linha SMBJ90CA da Good-Ark, p. 2](https://www.goodark.com/specification/SMBJ10A%20thru%20SMBJ220CA.pdf#page=2) combina `DX` e SMB. Essa combinação sustenta o estudo de um possível supressor bidirecional em paralelo com D6. A triagem de 1.268 entradas do [catálogo de logotipos da Huntington](https://reference.huntingtonaudio.com/semiconductor-logos), por semelhança de contornos e inspeção dos candidatos mais próximos, ficou inconclusiva. Uma marca de dois caracteres pode ter outros significados. **A análise não identifica peças de reposição.**

## Como foram feitas as medidas

1. Usamos as fotos [07](../../fotos/originais/07.jpg), [08](../../fotos/originais/08.jpg), [17](../../fotos/originais/17.jpg), [19](../../fotos/originais/19.jpg), [22](../../fotos/originais/22.jpg) e [23](../../fotos/originais/23.jpg). Elas incluem as duas faces marcadas inteiras com ao menos 16 pixels originais por milímetro na região. As fotos 02 e 15 têm menos de 9. As demais vistas registradas cortam ou omitem parte do par.
2. Aplicamos as [transformações de perspectiva](../dados/registro.csv) do verso a uma grade de 750 × 500 pixels, com `u = 50 × (X − 22)` e `v = 50 × (32 − Y)`. A escala usa a placa estimada em 100 × 75 mm. O cálculo lê as imagens e as transformações. As cotas dos modelos 3D não participam.
3. Marcamos manualmente as quatro bordas da face com a inscrição. Para cada lado, o programa procura o pico local mais próximo do gradiente mediano de brilho, até quatro pixels da marcação, usando os 80% centrais da aresta. No CSV, `fonte_EDTB` indica a origem de cada borda na ordem esquerda, direita, topo e base. `G` significa ajuste pelo gradiente e `M` conserva a marcação manual por falta de pico suficiente. Houve 45 ajustes e três bordas manuais em 48.
4. Para D6, a correlação normalizada procura em qual deslocamento horizontal a primeira solda se parece mais com a segunda. A busca cobre 1,00 a 2,80 mm. Para D11, as duas mudanças de brilho mais fortes de sinais opostos na faixa superior delimitam o metal visível. A solda pode aumentar a largura aparente em relação ao terminal nu. A coluna final tem significado diferente em cada peça.

| Grandeza aparente | Mínimo a máximo nas fotos | Mediana | Medianas ao retirar uma foto por vez |
|---|---:|---:|---:|
| D6 · largura | 3,76 a 3,96 | 3,84 | 3,80 a 3,88 |
| D6 · comprimento | 5,22 a 5,34 | 5,30 | 5,28 a 5,32 |
| D6 · passo das soldas | 1,86 a 1,90 | 1,88 | 1,88 em todas |
| D11 · largura | 3,40 a 3,74 | 3,43 | 3,42 a 3,44 |
| D11 · comprimento | 4,66 a 5,04 | 4,75 | 4,74 a 4,76 |
| D11 · faixa de metal | 2,02 a 2,14 | 2,08 | 2,06 a 2,10 |

Todos os comprimentos estão em milímetros. Os centésimos registram a aritmética da grade. A resolução física é inferior. Se duas bordas se deslocarem três pixels em sentidos opostos, a dimensão calculada muda 0,12 mm. As seis fotos compartilham a mesma referência de escala. O teste de exclusão de uma vista avalia a sensibilidade à amostra, sem corrigir um erro comum de escala, distorção de lente ou a altura dos corpos. Por isso a revisão mantém as dimensões simplificadas do CAD e as atribuições elétricas anteriores.

Para reproduzir a tabela e o gráfico a partir da raiz, com as [dependências do projeto](../requirements.txt) e o registro já versionado, execute `.venv/bin/python revisao09/analise/diodos.py`.
