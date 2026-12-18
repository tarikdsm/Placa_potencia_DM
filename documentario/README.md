# Como a fonte do UniFi Dream Router gera 54 V para PoE?

[![A placa 11-03259-07 e as saídas de 22 V e 54 V](capa.jpg)](https://www.youtube.com/watch?v=kKs-EwNNY8I)

**[Assistir no YouTube · Watch on YouTube](https://www.youtube.com/watch?v=kKs-EwNNY8I)** · [Baixar o filme completo](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_20min_Multilingue.mp4) · [Todos os arquivos](https://github.com/tarikdsm/Placa_potencia_DM/releases/tag/filme-20min) · [Primeiro minuto em português](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Abertura_pt-BR.mp4) · [English preview](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Abertura_en.mp4)

O secundário de potência tem quatro espiras. Como explicar as duas tensões nos conectores? A resposta começa numa fotografia, passa por uma reconstrução da montagem e termina quando os LEDs de uma câmera pedem mais energia. Acompanhe as duas curvas antes de escolher qual delas cai.

O documentário tem **20 minutos exatos**, 188 planos e 16 capítulos. As narrações sintéticas em português do Brasil e inglês seguem a mesma montagem. Os gráficos foram compostos nas duas línguas. Há cinco legendas selecionáveis com 376 entradas por idioma, música original e efeitos sincronizados.

As fotografias e filmagens são do acervo da placa. O áudio das filmagens ficou de fora da mixagem. As vozes usam [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M). A tipografia principal usa [Manrope](../visualizador/vendor/LICENSE-manrope.txt) e [Plex](../visualizador/vendor/LICENSE-plex.txt).

## Escolha sua versão

| Para | Arquivos |
|---|---|
| Ver no YouTube | [Abrir o documentário](https://www.youtube.com/watch?v=kKs-EwNNY8I) com gráficos em inglês. Na engrenagem do player, escolha a faixa de áudio ou o idioma das legendas. O [índice técnico](evidencias.md) abre cada capítulo no instante correspondente. |
| Assistir em um único MP4 | [Filme multilíngue](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_20min_Multilingue.mp4) com gráficos em português, duas faixas de áudio, cinco de legendas e capítulos. No VLC, escolha as faixas nos menus **Áudio** e **Legenda**. |
| Ver a edição totalmente em inglês | [Full video with English graphics and narration](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_YouTube_en.mp4) · [English transcript](transcricao.en.md) |
| Publicar no YouTube | [MP4 em português](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_YouTube_pt-BR.mp4) ou [MP4 em inglês](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_YouTube_en.mp4) mais o [kit de publicação](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Kit_YouTube.zip). O [guia do Studio](youtube/LEIA-ME.md) liga cada legenda e dublagem ao idioma correto. |
| Rever um trecho ou procurar uma peça | Salve o [reprodutor offline](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Assistir.html) na pasta dos dois MP4 **UDR_YouTube**. Abra o HTML no Chrome. Busque “LM5121”, clique em uma fala e troque o idioma sem voltar ao início. A busca acompanha a legenda escolhida. |
| Compartilhar o Short da câmera PoE | [22 V ou 54 V? · 50 s no YouTube](https://www.youtube.com/shorts/X_ccejruPjs) · [MP4 com dois áudios e cinco legendas](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/short-noite/UDR_Noite_Multilingue.mp4) · [Roteiro, evidências e produção](noite/README.md). A animação vertical mostra o que acontece com as duas saídas em uma simulação de carga. |
| Baixar a chamada anterior | [Chamada em português](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Short_pt-BR.mp4) · [English Short](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Short_en.mp4). São 40 s em 1080 × 1920, com tomadas verticais próprias e legendas na imagem. |
| Remontar o som | [Quatro pistas FLAC](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Pistas.zip) · [Mixagem em português](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Audio_pt-BR.flac) · [English mix](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Audio_en.flac) · [Como alinhar](pistas.md) |

## Como o YouTube escolhe o idioma

O [documentário](https://www.youtube.com/watch?v=kKs-EwNNY8I) e o [Short](https://www.youtube.com/shorts/X_ccejruPjs) têm o inglês como idioma original. Cada publicação reúne as versões de título, descrição e legendas em inglês, português do Brasil, espanhol, chinês simplificado e coreano. Cada voz tem uma mixagem completa, com música e efeitos.

- **Áudio.** O YouTube usa o [histórico e as preferências do espectador](https://support.google.com/youtube/answer/13338784?hl=pt-BR) para escolher entre as faixas disponíveis. Se o inglês estiver entre os [idiomas preferidos](https://support.google.com/youtube/answer/13339776?hl=pt-BR), o áudio original pode tocar mesmo no Brasil. Para ouvir a outra voz em um vídeo, abra **Configurações → Faixa de áudio** no player.
- **Texto.** Na escolha do [título, da descrição e das legendas](https://support.google.com/youtube/answer/7296123?hl=pt-BR), o YouTube leva em conta o idioma, a localização e os vídeos assistidos recentemente. Quem assiste decide se [ativa as legendas](https://support.google.com/youtube/answer/100078?hl=pt-BR) e pode escolher outro idioma para o texto.
- **No Short.** No navegador, abra **Mais ações → Legendas**. Se um controle estiver ausente na tela vertical, tente o [player convencional](https://www.youtube.com/watch?v=X_ccejruPjs). O [MP4 multilíngue](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/short-noite/UDR_Noite_Multilingue.mp4) permite selecionar as duas vozes e as cinco legendas sem depender da conta.

## Legendas e leitura por capítulo

| Idioma | Texto completo | Legendas com tempo |
|---|---|---|
| Português (Brasil) | [A fonte do UniFi Dream Router](transcricao.pt-BR.md) | [Legendas SRT](legendas/UDR.pt-BR.srt) |
| English | [Inside the UniFi Dream Router power supply](transcricao.en.md) | [Subtitles · SRT](legendas/UDR.en.srt) |
| Español | [Por dentro de la fuente de alimentación del UniFi Dream Router](transcricao.es.md) | [Subtítulos SRT](legendas/UDR.es.srt) |
| 简体中文 | [UniFi Dream Router 电源的内部结构与工作原理](transcricao.zh-Hans.md) | [中文字幕 SRT](legendas/UDR.zh-Hans.srt) |
| 한국어 | [UniFi Dream Router 전원 공급 장치의 구조와 작동 원리](transcricao.ko.md) | [한국어 자막 SRT](legendas/UDR.ko.srt) |

## Três partes para seguir a energia

1. **00:00 a 06:00** · Dos conectores ao microscópio. Fotos e vídeo dão lugar à nuvem de pontos. A montagem ganha cortes de uma via e de uma junta de solda. O filme acompanha o filtro de entrada, os diodos da ponte e a carga dos capacitores.
2. **06:00 a 14:02** · O flyback e os três fios. O carretel gira enquanto o contador acompanha as voltas de cobre. O filme investiga a fase do secundário, um pico no dreno, a identificação de D6 e o sinal óptico que volta ao primário.
3. **14:02 a 20:00** · O segundo conversor. Uma animação desacelera quatro microssegundos, explica a comutação do elevador e volta à câmera da abertura. O ensaio de carga coloca os dois ramos no mesmo gráfico e deixa uma pergunta sobre a pinagem de U4.

**[Veja as evidências por capítulo](evidencias.md)**. A [revisão 09](../revisao09/README.md) fornece a hipótese elétrica e a [fotogrametria da frente](../revisao10/fotogrametria/README.md) fornece medidas ópticas. A placa fotografada tem trechos ocultos. A montagem industrial é ilustrativa e a simulação depende das condições iniciais e das hipóteses elétricas. Os 13 terminais sem atribuição continuam em aberto. A rede e a energia residual nos capacitores oferecem risco de choque. Mantenha a placa desligada e não toque nos terminais.

## Conferência desta edição

O [relatório de verificação](qualidade.json) cobre os arquivos identificados pelas [somas SHA-256](SHA256SUMS.txt). Os dois cortes foram decodificados até o quadro 28.800, sem quadros pretos. Os trechos estáveis acima de três segundos foram revistos. São pausas de leitura em gráficos, esquemas e comparações. As duas prévias de um minuto terminam com um escurecimento gradual até o preto.

As cinco legendas foram extraídas do MP4 e comparadas com seus SRTs. As 1.880 entradas mantiveram texto e horário. A voz e a trilha estão na mesma linha do tempo nos dois cortes. A mixagem em português mede −15,4 LUFS e a inglesa, −15,6 LUFS. Em ambas o pico verdadeiro é −2,0 dBTP. Em cada plano foi conferida uma imagem por idioma, num total de 376 amostras.

## Reprodução do trabalho

Os arquivos prontos ficam em `resultados/UDR_20min/`. Eles são independentes do [filme anterior](../revisao09/filme/README.md). O código da nova edição trabalha em `.local/documentario/` e usa as fotos e malhas da R09. Nenhum comando de montagem envia arquivos para a internet.

```bash
./dm documentario
./dm documentario --sala
./dm documentario --en
./dm documentario --kit
./dm documentario --verificar
```

Para conferir downloads em outra pasta, use `./dm documentario --verificar /caminho/da/pasta`. O comando procura o [manifesto SHA-256](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/SHA256SUMS.txt) junto dos vídeos e, se estiver ausente, usa a [cópia deste repositório](SHA256SUMS.txt). Acrescente `--todos` para exigir a coleção completa. Em um clone sem os vídeos, os atalhos de exibição abrem a página de downloads.

### Ambiente de renderização

- Python 3.11, [dependências do repositório](../requirements.txt) e [dependências da revisão 09](../revisao09/requirements.txt). O motor 3D usa EGL e OpenGL 4.3. A fonte de texto Manrope e a monoespaçada Plex acompanham o [visualizador](../visualizador/vendor/).
- FFmpeg e FFprobe 6.1 com libx264, libass, libsoxr, AAC, FLAC e Noto Sans. A [exportação para o YouTube](https://support.google.com/youtube/answer/1722171?hl=pt-BR) usa H.264 High progressivo, YUV 4:2:0, BT.709, 2560 × 1440, 24 quadros/s e AAC-LC estéreo a 48 kHz. O índice do MP4 fica antes dos dados de mídia.
- Prepare o ambiente separado [das vozes da R09](../revisao09/filme/README.md#se-o-texto-da-voz-mudar) em `.local/voz/venv/` com os [requisitos da voz](../revisao09/filme/voz-requisitos.txt) e os arquivos [ONNX e vozes v1.0](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) em `.local/voz/`. O script confere os dois hashes e usa `pm_alex` para português e `am_michael` para inglês. Para esta edição, o comando abaixo faz a síntese.

```bash
./dm documentario --montar
```

A montagem completa refaz os capítulos e substitui **apenas os resultados desta edição**. O comando `./dm documentario --retomar` reaproveita os capítulos renderizados. Use-o somente após interrupção da mesma edição. Ao mudar o roteiro, as imagens, a duração ou a geometria, faça a montagem completa. O [script de montagem](montar.sh) mostra a ordem das etapas.

### Editar e conferir

- [Roteiro bilíngue](roteiro.txt), [traduções](traducoes.txt) e [montagem em quadros](montagem.json). Cada plano tem duas unidades de fala, delimitadas por `|`. A sintaxe `[texto~pronúncia]` permite escrever e pronunciar uma sigla de formas diferentes. A [edição](edicao.py) ajusta a duração dentro de cada plano, respeitando o corte comum. [Som](som.py) cria música, transições e duas mixagens.
- [Palco 3D](palco.py), [objetos](objetos.py) e [grafismos](cinema.py) usam o [motor da revisão 09](../revisao09/filme/motor.py). As cenas estão em [abertura](abertura.py), [construção](construcao.py), [primário](primario_doc.py), [controle](controle_doc.py) e [desfecho](fecho.py). Para inspecionar os capítulos 7 e 8, use `.venv/bin/python documentario/render.py --teste --tempos .2,.6,.88 7 8`. Os quadros de teste ficam em `.local/documentario/previas/`.
- [Entrega](entrega.py) concatena os capítulos e monta as faixas. `./dm documentario --auditar` requer os três MP4 longos, os dois M4A e os dois FLAC finais. [O verificador](verificar.py) confere os tempos de cada quadro, as legendas extraídas, os valores numéricos das traduções, os capítulos e a igualdade dos fluxos compartilhados. Ele decodifica as duas versões, procura telas pretas ou imagens paradas e mede volume e pico. Em cada plano, compara os dois canais de áudio com a mixagem sem perdas, sem deslocar os sinais para alinhá-los. O relatório local é `.local/documentario/qualidade.json`.
- [Sala de exibição](sala.py) reúne as imagens dos capítulos, os textos de todos os SRT e uma fonte local em um único HTML. Os vídeos permanecem separados. Para testar o HTML já montado no Chrome instalado, rode `.venv/bin/python documentario/testar_sala.py`.
- Com a preparação gráfica concluída, `.venv/bin/python documentario/prova.py` compara [um quadro por plano e idioma](prova.py) com uma nova renderização do mesmo instante. Essa verificação usa a luminância em 640 × 360 para localizar inversões de idioma, cenas ausentes ou deslocadas. Os resultados ficam em `.local/documentario/prova.json`.
- [Material de publicação](youtube.py) calcula os horários dos capítulos a partir do corte final. [Pacote](pacote.py) confere cada entrada dos dois ZIP contra sua origem antes de produzir o manifesto.
- Durante a renderização, `.venv/bin/python documentario/entrega.py --audio` já permite preparar as dublagens a partir dos FLAC finais. A montagem reutiliza o AAC quando as somas do arquivo de origem e da cópia comprimida e as opções do codificador conferem. Com as capas e os cortes curtos prontos, `.venv/bin/python documentario/verificar.py --extras` verifica os textos e as chamadas, incluindo os SRTs gerados em `.local/documentario/short/`.
