"""Sincroniza o inventário no HTML. Os centros nas fotos 1 e 2 são independentes do mapa em mm."""
import csv, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
pagina=root/'index.html'
antes,resto=pagina.read_text(encoding="utf-8").split("const data = [\n")
dados,depois=resto.split("\n];",1)
centros={r[1]:r[2:4] for r in json.loads("["+dados+"]")}
for i,xy in enumerate([[213,278],[213,286],[213,294],[213,502],[213,511],[294,502],[294,511]]):
    centros['XSM'+str(i+1)]=xy
saida=[]
with (root/'kicad/posicoes.csv').open(encoding='utf-8-sig') as stream:
    for item in csv.DictReader(stream,delimiter=';'):
        nome=item['referencia']
        row=[item['face'],nome,*centros[nome],item['descricao'],[int(i) for i in item['fotos'].split(',')],item['tipo']]
        saida.append(json.dumps(row,ensure_ascii=False,separators=(',',':')))
pagina.write_text(antes+'const data = [\n'+',\n'.join(saida)+'\n];'+depois,encoding='utf-8')
