# Caixa de entrada do projeto

**Coloque os arquivos em `_InBOX/` na raiz do clone.** Fotos, vídeos, documentos e subpastas podem vir juntos. A pasta está disponível nesta máquina. Em um clone novo, `./dm inbox` cria a pasta vazia. O Git não armazena diretórios vazios.

Durante as sessões de trabalho, o Codex faz a [triagem e a análise](../AGENTS.md). Fora de uma sessão, o material fica guardado para a próxima leitura. Os comandos abaixo também permitem fazer a triagem local. O comando de conclusão registra uma análise que já foi feita.

```bash
./dm inbox
./dm inbox --listar
./dm inbox --concluir IDENTIFICADOR "Resultado da análise e localização no projeto"
```

O [importador](../fotos/entrada.py) copia cada original para `acervo/recebidos/<sha256>/original/`, relê a cópia, confere a identidade do arquivo de origem e registra uma ficha local em `ficha.json`. Só então retira a entrada e as subpastas que ficaram vazias. Nomes iguais com conteúdos diferentes ficam separados. Conteúdo repetido compartilha a mesma cópia. A ficha preserva os caminhos de chegada, o histórico e os resultados. Um novo recebimento reabre a análise.

O comando identifica os formatos pelo conteúdo. Para fotos registra dimensões e orientação, para áudio e vídeo os fluxos e a duração, para PDF o número de páginas e para texto um trecho inicial. Arquivos ilegíveis ou de outro tipo continuam acessíveis no acervo para revisão. A interpretação técnica é uma etapa separada. O arquivo entregue, seus metadados e a ficha de triagem ficam fora do Git.

O importador espera pelo menos três segundos desde a última mudança do arquivo e verifica se há um escritor acessível em `/proc`. Links, itens especiais e arquivos com sufixo de cópia parcial permanecem na caixa. Se houver retenções, o comando indica a causa e devolve código 1. Uma nova passagem processa o que estiver pronto.

O ambiente Linux usa Python 3.11, Pillow, `file`, `pdfinfo` e `ffprobe`. Para testar com amostras em pastas temporárias, execute `.venv/bin/python -m unittest -v fotos.test_entrada`.
