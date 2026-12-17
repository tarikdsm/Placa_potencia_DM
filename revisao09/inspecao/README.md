# Inspeção da fonte UDR · revisão 09

**[Baixar o visualizador offline](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Inspecao_UDR.html)** · [Arquivo no repositório](../3d/Inspecao_UDR.html) · [Filme em português](../filme/README.md)

Salve o HTML e abra-o no Chrome ou em outro navegador moderno. O arquivo contém o [GLB da montagem](../3d/UDR_09.glb), os dados de ligação, as 33 imagens de referência em resolução de consulta, as curvas de 12 ensaios e as bibliotecas de exibição. O uso local dispensa servidor e rede. Os links externos do guia abrem as fontes na internet.

![Visualizador exibindo a montagem em perspectiva, o índice e os três fios de T1](previa.jpg)

## O que explorar

| Modo | Como usar |
|---|---|
| **Placa 3D** | Arraste para girar. Use a roda ou dois dedos para aproximar. Arraste com Shift ou dois dedos para deslocar. Clique em uma peça ou rótulo para revelar os dados, as fotos e a lista de pinos. Alterne entre frente, verso e vista explodida. |
| **Trilhas** | Escolha uma face e selecione uma ilha ou uma trilha. O painel apresenta os outros terminais propostos na mesma rede. O verso corresponde a um giro em torno do eixo horizontal. Ajuste o controle **Foto** para comparar a [imagem 07](../../fotos/originais/07.jpg) retificada com o desenho. |
| **T1** | Desloque o controle para afastar as camadas. Selecione N1 a N4 ou a folha. A separação vertical e as cores são ilustrativas. No painel, selecione um fio para voltar à montagem e localizar a solda. |
| **Simulação** | Compare os parâmetros de cada ensaio. Mova o cursor, o controle inferior ou as setas para ler a amostra mais próxima. Baixe as colunas exibidas em CSV. Os [dados originais](../simulacao/resultados) têm mais grandezas. |
| **Acervo** | Amplie cada imagem com a roda, com um clique ou com dois dedos. Use as setas para mudar de foto e Esc para fechar. As micrografias seguem as rotações do [índice](../../fotos/microscopia.csv). |

Use **/** para ir à busca. Experimente `U4`, `PU1.3`, `S24`, `T1_BLACK`, `T1_WHITE`, `T1_YELLOW` ou `RET_SW`. O filtro **Em aberto** reúne as posições com ao menos um terminal sem destino. O botão **34 em aberto** mostra as lacunas individualmente. A busca por S34 localiza uma marca óptica de borda fora da contagem de terminais.

O HTML também aceita fragmentos de endereço, por exemplo `Inspecao_UDR.html#T1.C`, `#PU1`, `#RET_SW`, `#camadas`, `#abertos` e `#curvas`. Quando o WebGL 2 estiver indisponível, as imagens pré-renderizadas substituem a rotação livre. A consulta das redes, das fotos e das curvas continua disponível.

## Interpretação

As 119 posições e os 313 terminais vêm de [montagem.json](../dados/montagem.json). Cobre aparente, inferência, hipótese e lacuna descrevem a evidência **local**. Veja os sinais de cada terminal. A continuidade de uma rede inteira não pode ser concluída a partir de um trecho visível.

Os percursos em amarelo são guiados pelas imagens, os verdes são inferências manuais e os azuis pontilhados foram calculados por A*. O botão de camadas alterna os **contornos das zonas**, antes do preenchimento do KiCad. O seletor de percursos permite ocultar as hipóteses de rota. Confira o [desenho de cobre preenchido](../kicad/UDR_09.kicad_pcb) no KiCad.

A escala da placa é aproximada. Há paralaxe nas partes altas das fotografias e trechos de cobre escondidos. As curvas usam [modelos de simulação](../simulacao/README.md) com parâmetros estimados. O circuito está ligado à rede e pode [reter energia perigosa](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333). Não usar o desenho para fabricação, energização ou reparo.

## Gerar e testar

Na raiz do projeto com o ambiente Python da revisão e o Chrome instalado, use `./dm 3d` para abrir o arquivo. O atalho `./dm 3d07` conserva o visualizador e o caderno da revisão anterior.

```bash
./dm inspecao
uv pip install --python .venv/bin/python playwright==1.66.0
.venv/bin/python revisao09/inspecao/validar.py
```

[gerar.py](gerar.py) lê a montagem, o roteamento, a matriz de registro, os CSV, as fotos e as imagens estáticas. Execute-o de novo se alterar qualquer uma dessas entradas. [validar.py](validar.py) percorre os quatro modos, verifica a identidade do GLB embutido por SHA-256 e testa o mapa dos fios, os terminais em aberto, a exportação de dados e cinco tamanhos de tela. Uma segunda sessão desliga o WebGL. Ambas as sessões verificam a ausência de requisições HTTP.

O HTML incorpora a distribuição local do Three.js, ícones Lucide e as fontes Manrope e IBM Plex Mono. As [licenças originais](../../visualizador/vendor) acompanham o arquivo.
