# 22 V ou 54 V? Qual tensão cai no UniFi Dream Router?

**[Assistir ao Short · Watch on YouTube](https://www.youtube.com/shorts/X_ccejruPjs)** · [Documentário de 20 minutos](https://www.youtube.com/watch?v=kKs-EwNNY8I) · [Canal @tarikdsm](https://www.youtube.com/@tarikdsm) · [Teste de carga aos 17:42](https://www.youtube.com/watch?v=kKs-EwNNY8I&t=1062s)

<a href="https://www.youtube.com/shorts/X_ccejruPjs"><img src="capa.jpg" width="270" alt="Câmera infravermelha sobre a placa do Dream Router. 22 V ou 54 V?"></a>

## 50 s · 20 min

| Idioma | YouTube Short | YouTube · 20 min | SRT · 50 s |
|---|---|---|---|
| Português (Brasil) | [22 V ou 54 V? Qual tensão cai no UniFi Dream Router?](https://www.youtube.com/shorts/X_ccejruPjs) | [Documentário completo](https://www.youtube.com/watch?v=kKs-EwNNY8I) | [Legendas](legendas/UDR_Noite.pt-BR.srt) |
| English | [22 V or 54 V? Which Voltage Dips in the UniFi Dream Router?](https://www.youtube.com/shorts/X_ccejruPjs) | [Full documentary](https://www.youtube.com/watch?v=kKs-EwNNY8I) | [Captions](legendas/UDR_Noite.en.srt) |
| Español | [¿22 V o 54 V? ¿Qué tensión cae en el UniFi Dream Router?](https://www.youtube.com/shorts/X_ccejruPjs) | [Documental completo](https://www.youtube.com/watch?v=kKs-EwNNY8I) | [Subtítulos](legendas/UDR_Noite.es.srt) |
| 简体中文 | [22 伏还是 54 伏？UniFi Dream Router 的哪一路电压会下降？](https://www.youtube.com/shorts/X_ccejruPjs) | [完整纪录片](https://www.youtube.com/watch?v=kKs-EwNNY8I) | [字幕](legendas/UDR_Noite.zh-Hans.srt) |
| 한국어 | [22V일까, 54V일까? UniFi Dream Router에서 어느 쪽 전압이 떨어질까?](https://www.youtube.com/shorts/X_ccejruPjs) | [다큐멘터리 전체 보기](https://www.youtube.com/watch?v=kKs-EwNNY8I) | [자막](legendas/UDR_Noite.ko.srt) |

Os links abrem a mesma publicação de cada vídeo. Veja [como o YouTube escolhe o idioma](../README.md#como-o-youtube-escolhe-o-idioma) e como mudar a voz e as legendas.

Choose captions in any of the five languages in the player. The multilingual MP4 includes English and Brazilian Portuguese narration.

## A câmera e a fonte

Quando escurece, uma câmera pode passar a consumir mais energia pelo cabo de rede. Qual saída da fonte sentiria a mudança? A animação dá tempo para um palpite, compara os dois mínimos simulados e volta ao enrolamento que alimenta os dois caminhos.

A edição de **50 segundos** foi criada para o formato vertical. A câmera, o plugue, a montagem da placa, as curvas e o enrolamento foram animados em 9:16. O roteiro, as vozes e a música foram produzidos para este Short. Nenhum trecho de áudio ou de vídeo do documentário entra na edição. A geometria e os dados vêm do mesmo projeto de engenharia reversa.

## Para assistir ou baixar

- O [MP4 multilíngue](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/short-noite/UDR_Noite_Multilingue.mp4) abre em português do Brasil. No VLC, use **Áudio** para mudar a voz e **Legenda** para escolher o texto.
- O [vídeo em inglês](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/short-noite/UDR_Noite_YouTube.mp4) contém a mixagem original enviada ao YouTube. A voz brasileira foi enviada como faixa de áudio adicional da mesma publicação.
- O [kit de produção](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/short-noite/UDR_Noite_Kit.zip) inclui as duas mixagens, as quatro pistas FLAC, a capa em 2160 × 3840, os cinco SRTs e as versões locais dos títulos e das descrições. Veja [todos os arquivos](https://github.com/tarikdsm/Placa_potencia_DM/releases/tag/short-noite).

## Como acompanhar a história

| Tempo | O que observar |
|---|---|
| 00:00 | A lente, o anel de infravermelho e a escolha entre as saídas de 22 V e 54 V. |
| 00:07 | O cabo de rede se conecta à porta PoE. A frente da fonte passa da nuvem de 1.241.911 pontos ao modelo CAD. |
| 00:15 | O simulador acrescenta 270 Ω em paralelo com 180 Ω no ramo de 54 V. A resistência equivalente passa a 108 Ω. |
| 00:20 | A curva amarela mostra a saída de 54 V. Em seguida aparece a de 22 V em verde-água. O marcador mede o intervalo entre os dois mínimos. |
| 00:32 | O transformador se abre. A animação refaz as quatro espiras e mostra de onde o elevador retira energia. |
| 00:45 | O nome do canal, o QR code e o endereço do repositório aparecem junto da indicação do vídeo completo. |

### De onde vieram os números

Os modelos da câmera e da conexão são ilustrativos. O ensaio é um degrau na **carga total** do ramo de 54 V. Ele não determina o consumo de uma câmera nem a capacidade de uma porta. As curvas são resultados de simulação. Para ler cada uma, use sua própria escala vertical. O eixo do tempo é comum.

- Os traçados de [degrau_nominal.csv](../../revisao09/simulacao/resultados/degrau_nominal.csv) são amostrados a cada 4 µs. Para marcar o fundo de cada curva, [o gráfico](curvas.py) inclui o mínimo e o instante do [resultado com passo adaptativo](../../revisao09/simulacao/resultados/resumo.json).
- Na saída de 54 V, o mínimo simulado é de 52,8503 V em 1,9466 ms. Na de 22 V, é de 21,6328 V em 2,7441 ms. A distância entre os mínimos é de aproximadamente 0,80 ms. É diferente do tempo de início das quedas.
- A [hipótese elétrica da revisão 09](../../revisao09/README.md), a [fonte dos dados](../../revisao09/dados/placa.txt) e o [índice técnico do documentário](../evidencias.md) distinguem observações e inferências. O percurso luminoso é um diagrama funcional. A placa real ainda tem conexões incertas. Este estudo é virtual. A tensão da rede e a carga residual são perigosas. Não energize a placa nem toque nos terminais.

## Acessibilidade

As duas vozes sintéticas do [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) têm mixagens próprias. A música original a 120 bpm, os efeitos e o vídeo compartilham o mesmo relógio. Cada legenda pode ser ligada de forma independente. Os números junto às curvas permitem acompanhar as duas saídas sem depender da cor.

O controle **Vídeo relacionado** leva ao documentário. Para acessar o projeto no mesmo celular, abra a descrição do vídeo completo. Na TV ou em outra tela, aponte a câmera para o código exibido no final. Ele abre o [repositório](https://github.com/tarikdsm/Placa_potencia_DM) diretamente.

## Produção e validação

O [roteiro](roteiro.tsv) tem duas frases por bloco. Em colchetes, a forma escrita vem antes do sinal de til e a leitura para a síntese vem depois. Os instantes de corte por idioma ficam em [montagem.json](montagem.json). Os títulos e as descrições estão em [youtube.json](youtube.json).

Para refazer o Short, prepare o [ambiente do documentário](../README.md#ambiente-de-renderização) e execute na raiz do projeto

```bash
./documentario/noite/montar.sh
```

A montagem usa a geometria da R09, a [nuvem da R10](../../revisao10/fotogrametria/README.md), as fontes locais, as bibliotecas de voz e os arquivos de simulação. [Os planos](cenas.py), [a óptica e o conector](palco_noite.py), [os gráficos](graficos.py) e [a partitura](partitura.py) são independentes das edições anteriores. A saída local fica em `resultados/UDR_Noite/`.

A [verificação](conferir.py) percorre o vídeo, compara os fluxos de áudio e vídeo, extrai as cinco legendas do MP4 e testa o QR code após a compressão em quatro resoluções. Consulte o [relatório](qualidade.json) e as [somas SHA-256 da edição](SHA256SUMS.txt).
