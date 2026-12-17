# Fonte 3D · Dream Router 11-03259-07

## Abrir no Linux ou Windows

Copie **Fonte-UDR-3D.html** para uma pasta local. Abra o Chrome, pressione **Ctrl + O** e selecione o arquivo. A placa, as 33 imagens de consulta, as fontes e o PDF estão incorporados. Só os links para fichas técnicas usam a internet. O arquivo funciona sem servidor e sem KiCad.

A cena usa WebGL quando disponível. Em uma sessão remota sem aceleração, o visualizador pode desenhar em 3D pela CPU. Para forçar esse modo, acrescente `#cpu` ao endereço do arquivo aberto e recarregue a página.

## Investigar a placa

[Exemplo de seleção do LM5121](previas/pu1.png) · [Vista explodida com as ligações propostas](previas/explodida.png)

1. Em **Pendências**, filtre por **Críticas**. O número no marcador corresponde à linha do painel. A área reúne peças que podem estar em faces opostas. Escolha uma referência para ir até ela.
2. Clique em uma peça ou pesquise pela referência ou marcação. Consulte **O que falta**, as fotos e os terminais disponíveis. O botão que mostra as contagens de redes e hipóteses leva à lista de vínculos. **Face oposta** projeta o centro da peça sobre o outro lado. O símbolo ↕ marca uma projeção.
3. Em **Ligações**, consulte as 17 redes locais inferidas nas fotos, as 45 hipóteses funcionais, os 31 trajetos observados e as 42 soldas. Clique em uma linha ou em uma referência. Nos espaços livres, o clique registra a posição e sugere peças e pendências próximas.
4. Para guardar descobertas, escreva no fim da ficha. Marque uma área revisada para acompanhar o progresso. O registro manual não altera o esquema KiCad nem o grau de evidência das ligações.
5. Em **Caderno**, exporte o **JSON** para preservar as notas ao mudar de nome, pasta, computador ou perfil do Chrome. Importe esse arquivo para reunir registros. O **CSV** lista as 113 posições com suas lacunas e as notas das peças e áreas.

Selecione **T1** para localizar seus três fios. Clique no fio ou pesquise a inscrição da solda para ver o verso. O dourado (amarelo) sai por baixo para **T1_YELLOW** (S24). Em cima, o branco vai a **T1_WHITE** (S33) e o preto a **T1_BLACK** (S32). As notas continuam associadas aos códigos S24, S33 e S32.

Arraste para girar, role para ampliar e use Shift com o arraste para deslocar. As teclas 1 a 4 alternam entre 3D, frente, verso e vista explodida. F enquadra a placa, R alterna referências, / abre a busca e Esc volta.

## Alcance e limites

A distribuição e as dimensões de aproximadamente 100 × 75 mm vêm do mapa fotográfico. O relevo, as alturas e os terminais são ilustrativos. As curvas verdes representam grupos de terminais que parecem ligados pelo cobre. As curvas lilás tracejadas sugerem relações funcionais, que podem incluir transferência óptica ou magnética. Os traços sobrepostos não indicam a rota física de uma pista. Não há continuidade verificada. A réplica não serve para fabricação, energização ou diagnóstico definitivo.

## Gerar novamente

Na raiz, execute `python3 visualizador/gerar.py` com Python 3.10 ou superior e FFmpeg disponível no PATH. No Windows com o ambiente local, use `& .\.venv\Scripts\python.exe -X utf8 visualizador/gerar.py`. A saída fica em [Fonte-UDR-3D.html](../Fonte-UDR-3D.html). As cópias de consulta das imagens ficam em `.local/mini`. O repositório inclui o HTML portátil e as 33 imagens de origem.

O gerador usa as 23 fotos JPG e os dez PNGs originais indicados no [registro da microscopia](../fotos/microscopia.csv), a geometria de [gerar_mapa.py](../kicad/gerar_mapa.py), as [redes locais](../esquema/redes_locais.csv), o [PDF](../esquema/Fonte_DM.pdf) e as [lacunas](lacunas.json). Ele valida os hashes das micrografias, as referências, as fotos e a cobertura das posições.

A pasta `vendor` inclui uma compilação local de Three.js 0.160.1 com RoundedBoxGeometry, ícones Lucide e as fontes Manrope e IBM Plex Mono. Os textos de licença estão nos arquivos LICENSE e na ajuda do visualizador.
