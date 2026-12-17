# Inspeção da fonte UDR · revisão 09

**[Baixar o visualizador offline](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Inspecao_UDR.html)** · [Arquivo no repositório](../3d/Inspecao_UDR.html) · [Filme em português](../filme/README.md)

Salve o HTML e abra-o no Chrome ou em outro navegador moderno. O arquivo contém o [GLB da montagem](../3d/UDR_09.glb), os dados de ligação, as 37 imagens de referência em resolução de consulta, 42 conjuntos de curvas e as bibliotecas de exibição. O uso local dispensa servidor e rede. Os links externos do guia abrem as fontes na internet.

![Visualizador exibindo a montagem em perspectiva, o índice e os três fios de T1](previa.jpg)

Para abrir as novas micrografias, procure **C23**, **XC5** ou **XQ1** e selecione a imagem no painel da peça. Em M13 e M14, use **Realce** para alternar a luminosidade e conferir a marcação com e sem o ajuste.

## O que explorar

| Modo | Como usar |
|---|---|
| **Placa 3D** | Arraste para girar. Use a roda ou dois dedos para aproximar. Arraste com Shift ou dois dedos para deslocar. Clique em uma peça ou rótulo para revelar os dados, as fotos e a lista de pinos. Alterne entre frente, verso e vista explodida. |
| **Trilhas** | Escolha uma face e selecione uma ilha ou uma trilha. O painel apresenta os outros terminais propostos na mesma rede. O verso corresponde a um giro em torno do eixo horizontal. Compare 13 tomadas alinhadas. O seletor **Foto 07** alterna a vista e a barra regula a opacidade. Use `F` ou **Só a foto** para retirar o desenho. |
| **T1** | Desloque o controle para afastar as camadas. Selecione N1 a N4 ou a folha. A separação vertical e as cores são ilustrativas. No painel, selecione um fio para voltar à montagem e localizar a solda. |
| **Simulação** | Compare os parâmetros de cada ensaio. Mova o cursor, o controle inferior ou as setas para ler a amostra mais próxima. Baixe as colunas exibidas em CSV. Os [dados originais](../simulacao/resultados) têm mais grandezas. |
| **Acervo** | Amplie cada imagem com a roda, com um clique ou com dois dedos. Use as setas para mudar de foto e Esc para fechar. As micrografias seguem as rotações do [índice](../../fotos/microscopia.csv). |

Use **/** para ir à busca. Experimente `U4`, `PU1.3`, `S24`, `T1_BLACK`, `T1_WHITE`, `T1_YELLOW` ou `RET_SW`. O filtro **Em aberto** reúne as posições com ao menos um terminal sem destino. O botão **13 em aberto** mostra as lacunas individualmente. A busca por S34 localiza uma marca óptica de borda fora da contagem de terminais.

O HTML também aceita fragmentos de endereço, por exemplo `Inspecao_UDR.html#T1.C`, `#PU1`, `#RET_SW`, `#camadas`, `#abertos` e `#curvas`. Quando o WebGL 2 estiver indisponível, as imagens pré-renderizadas substituem a rotação livre. A consulta das redes, das fotos e das curvas continua disponível.

## Guia de fotos

No visualizador, selecione **Em aberto** e **Guia de fotos** ou abra `Inspecao_UDR.html#guia`. Os 13 terminais sem destino se concentram nestas três regiões. O número no anel remete ao botão correspondente, que abre o mapa de trilhas. **Ocultar pontos** deixa a fotografia livre.

| Região | O que procurar |
|---|---|
| [U4, R34, R58 e R59](guia_U4.png) · verso | Seis terminais. Siga a faixa que entra sob o controlador e observe as extremidades junto à via de R34. |
| [PR11](guia_PR11.png) · frente | Duas pontas. O corpo escuro fica entre PC58 e PC23, acima da cola do indutor XL2. |
| [Entorno de U9](guia_U9.png) · verso | Cinco terminais. A luz lateral pode ajudar a distinguir uma solda sem componente de uma peça montada. |

![Guia com os seis pontos em aberto da região do controlador U4](guia_U4.png)

Na foto 08 os anéis acompanham as ilhas do CAD ou o centro visível das soldas na projeção do verso. Na foto 05 a posição é uma leitura direta em pixels. As correções visuais de [alvos.js](alvos.js) servem apenas ao guia. Os pontos continuam aproximados, sobretudo ao redor da cola e nas regiões encobertas.

Se houver novas imagens disponíveis, coloque-as na [caixa de entrada](../../acervo/README.md). Não remova cola ou componentes para fotografar. Mesmo desligada, a fonte [pode armazenar energia perigosa](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333).

## Da fotografia à simulação

![Comparação do pico no dreno entre o filme e a hipótese de XQ1](dreno.jpg)

Os atalhos a seguir funcionam anexando o fragmento ao endereço do HTML aberto. Por exemplo, `Inspecao_UDR.html#curvas/xq25` já posiciona o cursor no máximo do segundo traçado.

| Fragmento | O que comparar |
|---|---|
| `#curvas/xq127`, `#curvas/xq230`, `#curvas/xq25` | O pico no dreno do filme e o da chave sugerida por M13 e M14. O tempo zero marca o desligamento anterior ao pico em cada circuito. As janelas originais podem ser de ciclos distintos. |
| `#curvas/filtro5e80` | Perda de inserção dos dois capacitores X2 de M11 e M12 com dois valores de indutância diferencial de XL1. O eixo logarítmico cobre 10 Hz a 10 MHz. |
| `#curvas/filtro50`, `#curvas/filtro2` | Efeito de trocar a ordem dos capacitores com impedâncias de teste iguais ou diferentes. |
| `#curvas/retorno_coss`, `#curvas/retorno_dx` | Pico no fio preto com duas representações de XQ1 ou com o possível supressor D11. |
| `#curvas/passo_curva`, `#curvas/passo_fixo` | Efeito do passo máximo e da tolerância numérica sobre o pico de D6. Com Coss variável, o pico muda de 89,85 V para 114,43 V. |
| `#curvas/sl_filme`, `#curvas/sl_coss`, `#curvas/sl_canal` | Substituição de D6 pelo ajuste de teste com o sufixo 10T100, sem D11. |
| `#curvas/dx100`, `#curvas/dx111` | Tensão inversa de D6 e corrente que o possível supressor D11 conduziria em dois modelos estáticos. |
| `#curvas/d6_filme`, `#curvas/d6_coss`, `#curvas/d6_canal` | Dois retificadores de teste para as mesmas três representações de XQ1, sem D11. Consulte o [estudo do fio preto](../simulacao/retorno/README.md). |
| `#curvas/porta_xq`, `#curvas/dreno_xq`, `#curvas/preto_xq` | Compare a sequência entre a porta, o dreno e o terminal preto de T1, com duas resistências de acionamento. O eixo acompanha o relógio do primário. |
| `#curvas/carga_h8`, `#curvas/h8_lo`, `#curvas/h8_ho` | Compare a [média em 10 µs e os dois comandos](../simulacao/fabricante/README.md) com e sem os parâmetros dos transistores H8. Nos comandos, o zero no eixo de tempo marca a descida de PQ17 a 2,2 V. |
| `#curvas/opto`, `#curvas/optob`, `#curvas/pino_REF` | Tensão média por ciclo e ondulação em U7 nas hipóteses de colher a amostra antes ou depois de L7. |
| `#curvas/carga_TI`, `#curvas/rampa_TI`, `#curvas/portas_TI` | Resposta do LM5121 a uma mudança de carga, carga dos capacitores de saída e tensão entre porta e fonte de cada chave. |

Nas comparações de pico e de carga, a escala vertical é igual para as duas curvas. O visualizador combina os instantes dos dois CSV na região comum, interpola entre amostras vizinhas e conserva os extremos. A opção de salvar em CSV exporta os dados da comparação. Para as séries originais, consulte os [ensaios das micrografias](../simulacao/microscopia/README.md) e os [ensaios dos controladores](../simulacao/fabricante/README.md). O estudo de XQ1 é complementar ao do filme, que preserva a chave simplificada.

## Interpretação

As 119 posições e os 313 terminais vêm de [montagem.json](../dados/montagem.json). Cobre aparente, inferência, hipótese e lacuna descrevem a evidência **local**. Veja os sinais de cada terminal. A continuidade de uma rede inteira não pode ser concluída a partir de um trecho visível.

Os percursos em amarelo são guiados pelas imagens, os verdes são inferências manuais e os azuis pontilhados foram calculados por A*. O botão de camadas alterna os **contornos das zonas**, antes do preenchimento do KiCad. O seletor de percursos permite ocultar as hipóteses de rota. Confira o [desenho de cobre preenchido](../kicad/UDR_09.kicad_pcb) no KiCad.

## Conferir uma trilha

1. Pesquise `C25.2` e selecione o pino no resultado. O painel mostra as fotos cujo campo cobre a ilha.
2. Em **Fotos sobre a ilha**, alterne 07, 08 e 22. O ponto continua centralizado. O contorno tracejado marca o limite do recorte. Não há mistura de fotos nas áreas sem cobertura.
3. Pressione `F` para ver somente a fotografia. Repare na separação entre C25 e D6. Pressione de novo para avaliar o traçado proposto. No celular, use **Só a foto** e depois o ícone de camadas na barra inferior.
4. Compare também `R58.2` nas fotos 08 e 18, `U9.4` na 08 e `T1.A` na 07. Os nove nomes de rede iniciados por `U9_` ou `R58_59` indicam somente ligações locais.

![Mapa alinhado à foto 08, com a ligação local de U9 à ilha de R66](comparar.jpg)

As [matrizes de registro](../dados/registro.csv) convertem as fotos para as coordenadas do modelo. O alinhamento vale para o plano do cobre. Uma imagem pode cobrir a posição e ainda assim ter a trilha escondida pelo componente ou por reflexo. Nas fotos 02 e 15, a resolução original limita as ampliações.

A escala da placa é aproximada. Há paralaxe nas partes altas das fotografias e trechos de cobre escondidos. As curvas usam [modelos de simulação](../simulacao/README.md) com parâmetros estimados. O circuito está ligado à rede e pode [reter energia perigosa](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333). Não usar o desenho para fabricação, energização ou reparo.

## Gerar e testar

Na raiz do projeto com o ambiente Python da revisão e o Chrome instalado, use `./dm 3d` para abrir o arquivo. O atalho `./dm 3d07` conserva o visualizador e o caderno da revisão anterior.

```bash
./dm inspecao
uv pip install --python .venv/bin/python playwright==1.66.0
.venv/bin/python revisao09/inspecao/validar.py
```

[gerar.py](gerar.py) lê a montagem, o roteamento, as matrizes de registro, os CSV, as fotos e as imagens estáticas. Execute-o de novo se alterar qualquer uma dessas entradas. [validar.py](validar.py) percorre os quatro modos, verifica a identidade do GLB embutido por SHA-256 e testa as 13 fotos alinhadas, o mapa dos fios, os terminais em aberto, a exportação de dados e cinco tamanhos de tela. Uma segunda sessão desliga o WebGL. Ambas as sessões verificam a ausência de requisições HTTP.

O HTML incorpora a distribuição local do Three.js, ícones Lucide e as fontes Manrope e IBM Plex Mono. As [licenças originais](../../visualizador/vendor) acompanham o arquivo.
