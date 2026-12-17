"""Sincroniza o inventário no HTML. Os centros nas fotos 1 e 2 são independentes do mapa em mm."""
import csv, hashlib, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
pagina=root/'index.html'
antes,resto=pagina.read_text(encoding="utf-8").split("const data = [\n")
dados,depois=resto.split("\n];",1)
centros={r[1]:r[2:4] for r in json.loads("["+dados+"]")}
for i,xy in enumerate([[213,278],[213,286],[213,294],[213,502],[213,511],[294,502],[294,511]]):
    centros['XSM'+str(i+1)]=xy
saida=[]
micro={}
with (root/'fotos/microscopia.csv').open(encoding='utf-8-sig') as stream:
    for item in csv.DictReader(stream,delimiter=';'):
        key=item['id']
        arquivo=root/'fotos/originais/Dino-lite'/item['arquivo']
        if arquivo.exists() and hashlib.sha256(arquivo.read_bytes()).hexdigest().upper()!=item['sha256']:
            raise ValueError(f'Imagem divergente em {key} ({arquivo.name})')
        micro[key]=dict(file=item['arquivo'],refs=item['referencias'].split(','),
                        mark=item['marcacao'],note=item['interpretação'],
                        view=[float(item[k]) for k in ('giro_graus','centro_x_pct','centro_y_pct','ampliacao')])
usadas=set()
with (root/'kicad/posicoes.csv').open(encoding='utf-8-sig') as stream:
    for item in csv.DictReader(stream,delimiter=';'):
        nome=item['referencia']
        fotos=[int(i) if i.isdecimal() else i for i in item['fotos'].split(',')]
        usadas.update((i,nome) for i in fotos if isinstance(i,str))
        row=[item['face'],nome,*centros[nome],item['descricao'],fotos,item['tipo']]
        saida.append(json.dumps(row,ensure_ascii=False,separators=(',',':')))
if usadas!={(key,ref) for key,m in micro.items() for ref in m['refs']}:
    raise ValueError('Atualize as referências de microscopia no mapa do KiCad.')
inicio,fim=depois.split('const micro = {',1)
anterior,restante=fim.split('\n};',1)
json.loads('{'+anterior+'}')  # Impede que um delimitador ausente apague o código seguinte.
registros=[json.dumps(k)+':'+json.dumps(v,ensure_ascii=False,separators=(',',':')) for k,v in micro.items()]
depois=inicio+'const micro = {\n'+',\n'.join(registros)+'\n};'+restante
pagina.write_text(antes+'const data = [\n'+',\n'.join(saida)+'\n];'+depois,encoding='utf-8')
