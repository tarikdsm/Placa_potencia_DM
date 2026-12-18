# Do arquivo ao YouTube

**Título internacional**

Inside the UniFi Dream Router Power Supply | 22 V to 54 V for PoE

**Título em português**

Como a fonte do UniFi Dream Router gera 54 V para PoE?

**Capa sugerida**

`UDR_Capa_A.jpg` destaca a placa e os dois valores da abertura. Os números funcionam nos cinco idiomas. A opção B aproxima o roteador da placa. Para destacar as espiras do transformador, use a opção C em português ou inglês.

## Um vídeo com duas narrações

Para o lançamento internacional, use o corte com gráficos em inglês e vincule a narração em português ao mesmo vídeo. O YouTube usa as [preferências do espectador](https://support.google.com/youtube/answer/13338784?hl=pt-BR) para escolher o áudio entre as faixas disponíveis. O espectador pode [mudar as legendas no player](https://support.google.com/youtube/answer/100078?hl=pt-BR).

Como o vídeo tem 20 minutos, confirme antes do envio que a conta está [verificada para vídeos de mais de 15 minutos](https://support.google.com/youtube/answer/71673?hl=pt-BR). O acesso à dublagem em vários idiomas é uma função avançada separada.

1. Baixe [UDR_YouTube_en.mp4](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_YouTube_en.mp4) e o [kit de publicação](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Kit_YouTube.zip). Extraia o ZIP. O kit contém os complementos e o MP4 está separado.
2. Envie o MP4 pelo computador, inicialmente como privado. Defina **Inglês** para o vídeo, o título e a descrição. No kit, em `textos/en/`, use a primeira linha de `titulos.txt` e o conteúdo de `descricao.txt`. Preserve as quebras de linha dos [16 capítulos](https://support.google.com/youtube/answer/9884579?hl=pt-BR). Envie a [miniatura](https://support.google.com/youtube/answer/72431?hl=pt-BR) da pasta `capas/`.
3. Para dar transparência à produção, recomendo marcar **Sim** em [Atributos → Uso de IA](https://support.google.com/youtube/answer/14328491?hl=pt-BR). As duas vozes são sintéticas. A reconstrução, a animação e a trilha foram produzidas por código. A descrição explica o caráter virtual do ensaio.
4. Com [áudio em vários idiomas](https://support.google.com/youtube/answer/13338784?hl=pt-BR) habilitado, abra **Studio → Idiomas**, selecione o vídeo e acrescente **Português (Brasil)**. Em **Dublagem**, adicione `audio/UDR_Dublagem_pt-BR.m4a`. A faixa de 20 minutos já contém voz, música e efeitos. O som em inglês permanece no original. Confira antes se há uma dublagem automática no mesmo idioma.
5. Em cada idioma, envie o [SRT com marcação de tempo](https://support.google.com/youtube/answer/2734698?hl=pt-BR) correspondente, em UTF-8. Use as [traduções do título e da descrição](https://support.google.com/youtube/answer/6289575?hl=pt-BR) de cada pasta. Um título por vez.
6. Aguarde o processamento em 1440p. Confira um trecho de cada áudio, a troca de legendas e três pontos do vídeo. Em 07:25 começa o transformador, em 14:02 aparece a segunda fonte e em 17:42 começa o ensaio. Verifique os links na descrição. Após publicar, use `comentario.txt` como comentário fixado.

| Idioma no Studio | Legenda do documentário | Pasta de textos no kit |
|---|---|---|
| Português (Brasil) | `legendas/UDR.pt-BR.srt` | `textos/pt-BR` |
| Inglês | `legendas/UDR.en.srt` | `textos/en` |
| Espanhol | `legendas/UDR.es.srt` | `textos/es` |
| Chinês simplificado | `legendas/UDR.zh-Hans.srt` | `textos/zh-Hans` |
| Coreano | `legendas/UDR.ko.srt` | `textos/ko` |

Em `transcricoes/`, cada idioma tem um arquivo Markdown para leitura, com o tempo de início dos 16 capítulos. Para o campo de legendas do Studio, escolha o SRT correspondente na tabela.

### Se o idioma principal for português

Use [UDR_YouTube_pt-BR.mp4](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_YouTube_pt-BR.mp4) e `audio/UDR_Dublagem_en.m4a`. Os dois MP4 têm montagem idêntica. A dublagem muda apenas o som. O idioma dos gráficos é definido pelo MP4 enviado. Se o canal ainda não oferecer dublagem, o segundo corte permite uma edição independente em português. O [MP4 com todas as faixas](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_20min_Multilingue.mp4) é para assistir no computador, por exemplo no VLC.

### Chamada de 40 segundos

Escolha o [Short em português](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Short_pt-BR.mp4) ou o [Short em inglês](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Short_en.mp4). Use a primeira linha de `short.txt` como título e o restante como descrição. Os dois têm legendas gravadas na imagem no idioma falado. A pasta `short/` traz SRTs de 40 s para traduções ou acessibilidade. Depois do envio, selecione o documentário como [vídeo relacionado](https://support.google.com/youtube/answer/14075157?hl=pt-BR) do Short quando o canal tiver acesso a esse recurso.

### O que observar depois

O primeiro minuto apresenta o enigma sem revelar a resposta do ensaio. Compare a retenção na passagem para a montagem em 02:08 e na volta ao enigma em 14:02.

Depois de tornar o documentário público, se o canal tiver acesso ao [teste A/B do Studio](https://support.google.com/youtube/answer/13861714?hl=pt-BR), use **Somente miniatura** no computador. Mantenha o primeiro título e compare A, B e C no idioma principal. Avalie o tempo assistido junto com os cliques. Em uma segunda rodada, fixe a capa que teve melhor resultado e teste os três títulos de `titulos.txt`. Os arquivos para cada idioma estão em `textos/`.
