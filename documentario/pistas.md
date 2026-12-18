# Pistas de edição · A fonte do UniFi Dream Router

Cada arquivo é um FLAC de 24 bits a 24 kHz com 20 minutos exatos. Alinhe os quatro inícios em 00:00:00 na linha do tempo de 24 quadros por segundo. Mantenha o silêncio inicial e as pausas.

| Pista | Conteúdo |
|---|---|
| UDR_Voz_pt-BR.flac | Locução sintética em português brasileiro, mono |
| UDR_Voz_en.flac | Locução sintética em inglês, mono |
| UDR_Musica.flac | Trilha instrumental original, estéreo |
| UDR_Efeitos.flac | Transições, chaveamento e outros efeitos, estéreo |

Use uma voz por vez, centralizada. A [mixagem da edição](https://github.com/tarikdsm/Placa_potencia_DM/blob/main/documentario/som.py) aplica processamento de voz, reduz a música nas falas, controla os picos e converte a saída para 48 kHz. A soma simples das pistas terá volume e dinâmica diferentes.

Para dublagem no YouTube, use os arquivos **UDR_Dublagem** do [kit de publicação](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/filme-20min/UDR_Kit_YouTube.zip). Eles já incluem música e efeitos. As mixagens completas sem perdas também estão na [página do filme](https://github.com/tarikdsm/Placa_potencia_DM/releases/tag/filme-20min), sob os nomes **UDR_Audio_pt-BR.flac** e **UDR_Audio_en.flac**.
