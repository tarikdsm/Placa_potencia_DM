# Dream Router · Mapa físico da fonte 11-03259-07

Abra [a frente](frente.svg) e [o verso](verso.svg) no navegador. Use o zoom para ler as peças pequenas. Ao parar o ponteiro sobre um componente, o desenho mostra a referência, a descrição e os números das fotos. As duas vistas e o arquivo KiCad usam os mesmos dados.

**A escala de 100 × 75 mm é provisória.** A régua da foto 14 e as proporções das fotos gerais dão uma estimativa. A perspectiva, a altura dos componentes e a cola dificultam a leitura. O chanfro, o recorte de entrada, os diâmetros dos quatro furos e os contornos dos corpos são aproximados. A espessura de 1,6 mm é um parâmetro inicial sem medição.

## Edição no KiCad

Para rotacionar a réplica, abra o editor da placa e use **Alt + 3**. As vistas estáticas mostram a [frente em 3D](frente-3D.png) e o [verso em 3D](verso-3D.png). Os volumes coloridos são aproximações para leitura visual. O gerador [volumes.py](volumes.py) cria modelos VRML próprios para o visualizador do KiCad. Mantenha a pasta `volumes` junto da placa.

As alturas, terminais e cores são ilustrativos. Foram omitidos cola, chicotes e detalhes ocultos. FIG_F e FIG_B são duas anotações gráficas travadas para os aros e caminhos aparentes. Não entram nas 113 posições. Os quatro aros amarelos no verso indicam as soldas da provável ponte XBR1. As vistas não permitem conferir encaixes, polaridade, continuidade ou distâncias de isolamento.

Abra [Mapa_DM.kicad_pro](Mapa_DM.kicad_pro) e entre no editor da placa. Também é possível abrir [a placa](Mapa_DM.kicad_pcb) diretamente. Cada posição é um objeto editável com a descrição no campo de valor. O mapa é independente do esquema.

| Vista | Camadas a exibir |
| --- | --- |
| Frente, entrada à direita | F.Fab, F.SilkS e Edge.Cuts |
| Verso, entrada à esquerda | B.Fab, B.SilkS e Edge.Cuts, com a vista invertida horizontalmente |
| 31 trechos aparentes do verso | Dwgs.User |
| 42 pontos de solda observados | Eco1.User |
| Observações sobre o desenho | Cmts.User |

O [inventário de posições](posicoes.csv) contém 113 registros, 26 da frente (F) e 87 do verso (B). As coordenadas das duas faces usam a origem no canto superior esquerdo da frente, com X para a direita e Y para baixo. O ângulo é o da face fotografada, positivo no sentido horário. As casas decimais resultam do cálculo de escala e não indicam precisão de medição.

O prefixo **X** identifica nomes locais. XG1 localiza uma área coberta por resina azul. O tracejado assinala cinco posições aparentemente livres, PC56, U9, D13, D2 e R21. Uma interrogação indica leitura ou identificação pendente. A ausência de uma peça no desenho pode decorrer de oclusão ou de falta de detalhe.

**T1 (ATQ27)** tem três fios identificados pelo proprietário. Com a entrada CA à direita, o dourado (amarelo) sai por baixo para T1_YELLOW. O branco e o preto saem por cima para T1_WHITE e T1_BLACK, respectivamente. Os trajetos 3D até as soldas são aproximados. Passe o ponteiro sobre os três pontos no [verso](verso.svg) para conferir cada cor.

**XBR1** indica uma provável ponte retificadora. O proprietário informou a terminação 406 no corpo preto fino, com quatro terminais. A fileira destacada em amarelo no verso corresponde às quatro soldas alinhadas das fotos 7 e 15. Na escala provisória, os três intervalos juntos medem cerca de 15,7 mm, com passo médio de aproximadamente 5,2 mm. A foto não permite escolher entre GBL406, GBU406 e outras possibilidades nem definir a ordem dos terminais.

O mapa é documental e não serve para fabricação. Os segmentos mostram percursos parciais vistos na foto 7. Não há pinagem, ilhas elétricas, redes ou planos de cobre. A validação do arquivo no KiCad verifica a geometria representada e não atesta continuidade, isolamento ou funcionamento.

## Fotografias e micrografias

Os números de 1 a 23 em `posicoes.csv` remetem às fotos gerais. M01 a M14 identificam as [micrografias Dino-Lite](../index.html#microscopia). O [registro de microscopia](../fotos/microscopia.csv) associa as referências aos arquivos e guarda a leitura, a interpretação, o enquadramento da prévia e o SHA-256 do PNG original. O mapa usa o mesmo registro para anotar as referências no KiCad e nas vistas SVG.

Mantenha os PNGs com os nomes de captura em `fotos/originais/Dino-lite`. Após atualizar o inventário com o gerador, execute `python -X utf8 ../fotos/sincronizar.py` a partir de `kicad` para atualizar a página. O sincronizador verifica os arquivos locais presentes e a correspondência entre as duas tabelas.

## Ajuste das dimensões

O [gerador](gerar_mapa.py) usa apenas a biblioteca padrão do Python 3. Guarde uma cópia das edições manuais antes de executá-lo. Ele regrava a placa, o CSV e as duas vistas na própria pasta. Para reproduzir a escala inicial, execute na pasta `kicad` o comando abaixo.

```powershell
python -X utf8 gerar_mapa.py --largura 100 --altura 75 --espessura 1.6
```

A opção `--furos` recebe quatro diâmetros em milímetros na ordem superior esquerdo, superior direito, inferior esquerdo e inferior direito, vistos da frente. Para corrigir posições individuais, altere os registros `f(...)` e `b(...)` no gerador ou edite a placa diretamente no KiCad.
