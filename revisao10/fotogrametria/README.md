# Quanto mede cada peça

[**Nuvem colorida em PLY**](../3d/Frente_UDR.ply) · [Medidas e testes de sensibilidade](medidas.csv) · [Câmeras](poses.json) · [Centros dos furos](controle.csv) · [Resíduos do registro](residuos.json) · [Pares usados](nuvem.json)

A altura mudou a leitura das fotos do microscópio. O bloco cinza maior é mais estreito do que o primeiro modelo, e a aba da chave junto a T1 fica bem mais baixa. Para testar essas duas observações, triangulamos a frente da placa a partir dos filmes e das fotografias. A nuvem não usa os modelos de componentes, suas cores ou a lista de redes.

## Dos pixels às dimensões

As coordenadas na tabela estão em mm. A origem é o canto superior esquerdo da frente, X cresce para a direita, Y para baixo e Z para fora do laminado. **A escala depende da hipótese de placa de 100 × 75 mm e dos quatro centros adotados.** A altura é a distância até o topo visível. Inclui o espaço entre a peça e o laminado. DX e DY descrevem o contorno que o algoritmo conseguiu seguir.

| Alvo | Contorno aparente em mm | Altura do topo | Variação de Z ao retirar um grupo por vez | O que a imagem permite concluir |
|---|---:|---:|---:|---|
| C23, M11 | 7,92 × 18,08 | 14,30 | 14,24–14,38 | O bloco de 8 × 18 mm explica o contorno. |
| XC5, M12 | 5,71 × 12,75 | 12,01 | 11,95–12,04 | As bordas arredondadas são compatíveis com uma caixa de 6 × 13 mm. |
| XQ1, aba em M13 e M14 | 8,88 × 1,28 | 13,60 | 13,60–14,53 | A aba é curta. O brilho recorta a largura visível. |
| XQ1, plástico | 10,04 × 3,45 | 12,51 | 12,38–12,97 | Há dois níveis distintos no topo. |
| XL2 | 13,04 × 12,96 | 6,00 | 5,92–7,36 | A cola encobre as bordas. A nuvem da região de “121” também fica perto de 6 mm. |
| XC1 / XC2 / XC6 | Ø 12,93 / 9,13 / 3,06 | 26,30 / 17,97 / 11,61 | ver tabela completa | Medimos o círculo de metal **dentro** da capa. O diâmetro externo é maior. |
| XC3 / XC4 | Ø 9,73 / 9,75 | 11,87 / 11,88 | ver tabela completa | Os topos estão quase na mesma altura. |
| PC58 / PC64 / PC5 | Ø 6,06 / 6,08 / 6,14 | 5,68 / 7,58 / 7,70 | ver tabela completa | PC58 é o mais baixo dos três. |

As colunas de variação mostram a sensibilidade à escolha das imagens, sem garantia estatística. Os quadros de um filme têm erros correlacionados. Repetir o ajuste com as mesmas fontes não detecta um erro comum de escala.

O [catálogo MPX2](https://datasheet.datasheetarchive.com/originals/crawler/europtronic.com/9397513deee6a11db9c4964979c6d17c.pdf#page=4) orientou a R09. As caixas variam dentro da família. Agora o exemplo de [330 nF com passo de 15 mm e caixa de 8 × 14,5 × 18 mm](https://www.elektronik.ropla.eu/en/magazyn/magazyn/?ic=EUR0012) se ajusta melhor a C23. O valor vem da inscrição M11. O código de compra permanece indeterminado. A diferença de altura entre plástico e aba é coerente com o [desenho do HCI70R600, p. 7](https://www.semihow.com/admin/product2/down.php?prdcode=2401120082&no=1#page=7). O prefixo oculto e o caminho sob a resina continuam em aberto.

## Registro e limitações

Foram usados os JPEGs 01, 03 a 06 e 10 a 14, mais 59 quadros sem nova compressão com perda. Nos filmes 9553 e 9554 começamos no índice 5 e avançamos de 18 em 18. No 9556, de 25 em 25. A contagem parte do zero. [As assinaturas](fontes.sha256) identificam os arquivos no repositório.

1. O COLMAP acha feições SIFT e estima câmeras com um coeficiente de distorção radial, uma câmera por pasta. O primeiro ajuste registrou 68 das 69 vistas, 22.399 pontos e 135.011 observações, com erro médio de reprojeção de 0,77 pixel. A foto 10 ficou sem pose. A 01 ficou fora da medição métrica por discordar dos furos. Restaram 8 fotos e 59 quadros.
2. Para o [controle](controle.csv) identificamos as coroas dos furos de fixação por cor e elipses, com seleção por posição na sequência. As fotos aproveitam os [centros da comparação plana](../../revisao09/analise/faces/frente.csv). O centro do primeiro pixel no COLMAP é (0,5, 0,5). A sequência de furos é superior esquerdo, superior direito, inferior esquerdo, inferior direito.
3. A placa muda de posição em relação ao fundo. Estimamos para cada filme escala, rotação e translação pela interseção dos raios, seguidas de ajuste robusto das interseções com Z = 0. Para as fotos usamos o grupo comum aos filmes 9553 e 9556. Cada entrada de `poses.json` contém centro, transformação de eixos da placa para a câmera, parâmetros [f, cx, cy, k], largura e altura. Como Y aponta para baixo, a matriz tem determinante −1.
4. As distâncias medianas aos centros usados no próprio ajuste ficaram em 0,051 mm, 0,045 mm e 0,150 mm nos três filmes. O maior resíduo foi 0,934 mm em um furo parcialmente visível. Nas fotos com controle, a mediana foi 0,280 mm. Esses resíduos descrevem o ajuste no plano. Não são tolerâncias para furos, altura ou montagem.
5. Num retângulo, amostramos 19 perfis de 101 pontos por aresta e exigimos concordância de pelo menos 53% dos perfis. Para cada círculo, usamos até 72 raios, espaçados de 5°. O ajuste robusto procura o Z que faz os contornos coincidir entre as vistas. Em seguida desconsidera resíduos maiores ou iguais a 0,47 mm nas retas e 0,36 mm nos círculos e refaz o ajuste. Dos 31.574 candidatos da rodada completa, 27.388 passaram. O programa repete a medição retirando cada um dos filmes e depois todas as fotos.
6. Nas linhas `z_imposto` fixamos a altura para localizar X e Y onde reflexos, contatos ou cola confundem a borda. Para PQ16 a largura de 6 mm supre o lado coberto. A região clara de PC56 mede apenas a parte mais brilhante da solda. O tamanho da ilha de cobre foi estimado com a ficha da série PM. Em PR11 o corpo parcialmente visível não revela o valor nem as ligações.

## O que existe no PLY

O arquivo contém **1.241.911 pontos**, com XYZ em mm, RGB e uma propriedade inteira `pairs`. A origem está no centro da placa, na superfície dos componentes. X = x − 50, Y = 37,5 − y, Z = z. Para sobrepor ao GLB em metros, use (X, Z, −Y) dividido por mil. O PLY não contém peças paramétricas nem condutores inferidos.

Os 86 pares vêm apenas das duas tomadas oblíquas. A distância entre os centros de câmera vai de 17,5 a 41,5 mm. Retificamos cada par no sistema da placa. O StereoSGBM procura a disparidade nos dois sentidos e descarta discordâncias a partir de 1,15 pixel. A triangulação gerou 21.452.716 amostras antes do recorte fino e da fusão.

O recorte segue os limites do laminado e exclui as regiões mais afastadas. Para aceitar uma célula de 0,16 mm exigimos ao menos três pares, suporte local em 3 × 3 × 3 células e um grupo de pelo menos doze células contíguas. Cada ponto é a média das posições e cores que caíram na célula. A coluna `pairs` conta pares distintos, que podem compartilhar um quadro. **Os vazios em fita, metal e plástico brilhante indicam falta de correspondência.** Fios flexíveis, sombras e reflexos podem produzir pontos deslocados. A nuvem mostra somente a frente.

## Como reproduzir

Na raiz, com as dependências de [revisao10/requirements.txt](../requirements.txt) instaladas, execute os comandos individualmente conforme o objetivo.

```bash
./dm fotogrametria --conferir
./dm fotogrametria --nuvem --repetir
./dm fotogrametria --calibrar
```

O primeiro relê todas as imagens, compara as tabelas com as câmeras publicadas e verifica o PLY por SHA-256. O segundo reconstrói também os 86 pares em pasta temporária, sem substituir o resultado. Bibliotecas, CPU e arredondamento podem mudar os últimos dígitos. O terceiro cria uma solução alternativa em `.local/r10/fotogrametria/mapa-…/poses.json`. Passe o caminho impresso a `./dm fotogrametria --medir --poses CAMINHO` para comparar. A resolução do COLMAP varia com a ordem de execução dos processos. Ao recalibrar do zero, as 67 vistas úteis se repetiram e as diferenças nos centros ajustados e alturas ficaram abaixo de 0,02 mm em cada eixo para este lote.

Os comandos `--medir` e `--nuvem` sem modificadores regeneram os respectivos produtos no projeto a partir das poses de referência.
