# Por dentro da fonte do UniFi Dream Router

[![Capa do filme sobre a fonte do UDR](capa.jpg)](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Por_dentro_da_fonte_legendado.mp4)

**14min57s · 13 capítulos · narração e legendas em português brasileiro**

Dois fios saem por cima de T1. Um terceiro aparece debaixo da cola. O filme segue a energia da tomada aos conectores, abre o transformador em 3D e compara a hipótese de funcionamento com as fotografias e as curvas calculadas por dois simuladores.

## Arquivos para assistir, editar e publicar

| Arquivo | Uso |
|---|---|
| [Prévia de 45 s](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Previa_45s.mp4) | Apresentação em 1280 × 720 com legendas fixas, uma abertura rápida de T1 e encerramento exclusivo. |
| [MP4 com legendas fixas](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Por_dentro_da_fonte_legendado.mp4) | Exibição direta em celulares, televisores e navegadores. O texto faz parte da imagem. |
| [MP4 com legenda selecionável](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Por_dentro_da_fonte.mp4) | Imagem limpa para edição e publicação. O arquivo inclui a faixa de legenda em português. |
| [Legenda SRT](Por_dentro_da_fonte.pt-BR.srt) · [Transcrição](transcricao.md) | 312 legendas em UTF-8 e leitura contínua por capítulo. Envie o SRT junto do MP4 limpo se a plataforma não importar legendas internas. |
| [Descrição pronta](descricao.txt) · [Marcas de tempo](capitulos.txt) | Título, resumo, capítulos, fontes e créditos para a página do vídeo. |
| [Capa principal](capa.jpg) · [O terceiro fio](capa_fio.jpg) · [Interior de T1](capa_t1.jpg) | Três opções de miniatura em 1920 × 1080. |
| [Narração](narracao.flac) · [Música](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/musica.flac) · [Efeitos](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/efeitos.flac) · [Mixagem](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/mixagem.flac) | Faixas sem perdas, alinhadas no início. A mixagem aplica processamento de voz, redução da música durante as falas e controle de nível. |
| [Pacote da revisão 09](https://github.com/tarikdsm/Placa_potencia_DM/releases/tag/placa-09) | Downloads grandes, documentos, modelos editáveis e somas SHA-256. |

Os dois MP4 completos têm **21.534 quadros**, 1920 × 1080, 24 quadros/s, H.264 High, BT.709 e áudio AAC estéreo a 48 kHz. A medição do AAC da edição publicada resultou em **−16,2 LUFS integrados e −2,0 dBTP**. O tempo total exato é 897¼ s.

## O que aparece na tela

- **00:00 a 04:21** · Os três fios de T1, o alinhamento das fotos, os dois capacitores cinza do filtro e o percurso da corrente nos dois semiciclos.
- **04:21 a 09:00** · Leitura do provável MOSFET sob a cola, abertura e fechamento da chave, construção do ATQ27-455, fase dos enrolamentos, retorno do retificador, derivação da folha de cobre e efeito da indutância de dispersão.
- **09:00 a 12:36** · Realimentação por luz, conversor síncrono, resistor de medida e limite de corrente do modelo.
- **12:36 até o final** · Degrau de carga, comparação entre ngspice e LTspice, ensaio com o [modelo de PU1 da TI](../simulacao/fabricante/README.md) e as conexões que permanecem em investigação.

Após ver o capítulo 7, abra o [estudo do fio preto](../simulacao/retorno/README.md) ou a seção **Simulação** do [visualizador](../inspecao/README.md). É possível repetir a comparação com dois modelos adicionais de D6, alterar o limite proposto para D11 e ver o que muda quando a porta de XQ1 leva mais tempo para carregar. Essas variações complementam o circuito usado no filme.

As cenas de PQ9, PQ16 e PQ17 comparam as marcas D011 e B030 com os [encapsulamentos H8](../README.md#quais-são-os-três-mosfets-do-elevador). No capítulo 8, a primeira linha de picos usa a mesma chave equivalente das curvas narradas. A segunda mostra a [simulação complementar com a curva de capacitância de XQ1](../simulacao/microscopia/README.md). Além da capacitância, o segundo modelo adota outra resistência de condução e evita duplicar a capacitância da junção. Os dois valores de dispersão de T1 são reproduzidos nas mesmas condições de entrada e carga.

As [micrografias M11 a M14](../README.md#capacitores-cinza-e-chave-colada-a-t1) permitiram ler 0,33 µF e 0,1 µF nos capacitores de filme e propor o HCI70R600 para XQ1. O início da marcação fica parcialmente encoberto. O ponto de solda do fio dourado foi confirmado pelo proprietário. A atribuição à folha de cobre é uma interpretação da [ficha da Semitel, pp. 3, 4 e 7](https://www.semitelint.com/download_detail_74e1jUltPYLMrhzK6ECpi3re4poKWQueoWqFWS6Z4BA#page=3) e da [foto 22](../../fotos/originais/22.jpg). As formas de onda vêm dos [circuitos e dados de simulação](../simulacao/README.md). Posições, cores das camadas internas, trajetórias luminosas e velocidades de animação servem para visualizar o princípio de funcionamento. Consulte as [hipóteses, evidências e referências](../README.md) antes de interpretar os valores.

**Segurança elétrica.** O estudo é virtual. A placa trabalha ligada à rede e [pode reter energia perigosa nos capacitores](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333). Não fabricar, energizar ou aplicar na placa física os ensaios apresentados.

## Como foi produzido

O [roteiro](roteiro.txt) divide a narração em 156 tomadas. A [linha do tempo](tempos.json) liga cada frase ao quadro de entrada, às animações e às legendas. A narração é sintética, em português do Brasil, com a voz `pm_alex` do [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M). A [trilha e os efeitos](trilha.py) foram sintetizados para o filme. Não há banco de músicas ou áudio das gravações de câmera na mixagem.

O [motor 3D](motor.py) usa o mesmo [gerador de sólidos](../modelo/componentes.py) da montagem em GLB, no Blender e no KiCad. A câmera, a iluminação, os cortes e o movimento de peças são calculados quadro a quadro. Os planos estão separados em [entrada e ponte](entrada.py), [primário e transformador](primario.py) e [controle e ensaios](controle.py). As fotografias, micrografias e quatro filmagens pertencem ao acervo do projeto. Os MOV passam por conversão de HDR para SDR durante a preparação. As fontes visuais são Manrope, IBM Plex Mono e DejaVu Sans.

## Reproduzir no Linux

Na raiz do clone, use os atalhos abaixo. Para verificar arquivos baixados, salve os **dois MP4** em `resultados/` com os nomes da edição. Para gerar o filme, a locução e as curvas necessárias já estão no repositório.

```bash
./dm assistir
./dm assistir --legendado
./dm assistir --previa
./dm filme --verificar
./dm filme
```

Para a [prévia](previa.py), rode `./dm filme --previa`. Ela aproveita as oito primeiras tomadas, com um novo corte interno de T1 e uma vinheta de encerramento. Os 1.080 quadros seguem o áudio da abertura até a pausa depois da fala sobre o aumento da corrente. O acorde final é sintetizado à parte.

O comando `./dm filme` renderiza as duas edições e substitui os MP4 locais. `./dm filme --retomar` aproveita os capítulos prontos de uma renderização interrompida. Após alterar o roteiro, as imagens ou o modelo, faça uma renderização completa para evitar misturar versões.

- Ambiente testado com Python 3.11, FFmpeg e FFprobe 6.1, libx264, zscale, tonemap, libsoxr, DejaVu Sans e OpenGL 4.3 ou superior por EGL. A geração das imagens usa GPU e dispensa uma sessão do Blender. As dependências estão em [requirements.txt](../../requirements.txt) e [revisao09/requirements.txt](../requirements.txt).
- `entrega.sh` prepara as mídias, gera as malhas numéricas, cria as capas e a trilha, renderiza as duas imagens de cada capítulo e chama [publicar.py](publicar.py). A etapa de publicação salva arquivos no computador. Não envia o filme para um serviço externo.
- `./dm filme --verificar` decodifica os dois MP4 integralmente, compara os capítulos e os 312 textos e tempos da faixa selecionável com o SRT, verifica a cadência dos quadros, compara a região das legendas fixas nas duas versões quadro a quadro e mede o áudio. O relatório local fica em `.local/r09/filme/controle.json`.
- Para revisar um capítulo sem exportar o filme todo, após a preparação, execute `.venv/bin/python revisao09/filme/render.py --teste 06 --tempos .2,.6,.85`. Os JPEGs ficam em `.local/r09/filme/prev/`.

### Se o texto da voz mudar

A geração de voz é opcional. Em [roteiro.txt](roteiro.txt), `|` separa as duas legendas da tomada. A notação `[texto~pronúncia]` permite escrever uma sigla na tela e ler uma aproximação fonética. Use um ambiente Python separado para as [dependências de voz](voz-requisitos.txt). Obtenha os arquivos de pesos e vozes na [distribuição ONNX v1.0](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) em `.local/voz/`.

```bash
uv venv --python 3.11 .local/voz/venv
uv pip install --python .local/voz/venv/bin/python -r revisao09/filme/voz-requisitos.txt
sha256sum .local/voz/kokoro-v1.0.onnx .local/voz/voices-v1.0.bin
.local/voz/venv/bin/python revisao09/filme/montagem.py
```

| Arquivo | SHA-256 usado nesta edição |
|---|---|
| `kokoro-v1.0.onnx` | `7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5` |
| `voices-v1.0.bin` | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |

[voz.py](voz.py) cria uma cópia local da rede que também retorna a duração dos fonemas. [montagem.py](montagem.py) monta a locução e os tempos. Se mudar a duração, confira as deixas visuais, as legendas, a transcrição e as marcas de capítulo em `descricao.txt` antes de renderizar de novo.
