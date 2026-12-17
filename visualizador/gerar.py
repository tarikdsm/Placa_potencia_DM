"""Empacota o mapa UDR em um único HTML para abrir por file://, também no Linux."""
from pathlib import Path
import base64, csv, html, json, sys, subprocess, hashlib
base = Path(__file__).resolve().parent
root = base.parent
vendor = base/'vendor'
tmp = root/'.local'/'mini'
tmp.mkdir(exist_ok=True, parents=True)
sys.path.insert(0,str(root/'kicad'))
import gerar_mapa as k

def read(p):
    return p.read_text(encoding='utf-8-sig')
def b64(p):
    return base64.b64encode(p.read_bytes()).decode('ascii')
def js(x):
    return json.dumps(x, separators=(',',':'), ensure_ascii=False).replace('</','<\\/')
def rows(path):
    return list(csv.DictReader((root/path).open(encoding='utf-8-sig'),delimiter=';'))
def at(x,y):
    return [round(t,3) for t in k.mm(*k.verso(x,y))]
def jpeg(p):
    # Cópias apenas para visualização, sem EXIF e sem alteração dos arquivos de origem.
    dst=tmp/(p.stem+'.jpg')
    if not dst.exists() or dst.stat().st_mtime_ns < p.stat().st_mtime_ns:
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(p),'-map_metadata','-1',
                        '-vf',r'scale=min(1800\,iw):min(1800\,ih):force_original_aspect_ratio=decrease:force_divisible_by=2',
                        '-frames:v','1','-q:v','3',str(dst)],check=True)
    return 'data:image/jpeg;base64,'+b64(dst)
originals=root/'fotos/originais'
photo={str(i):jpeg(originals/f'{i:02}.jpg') for i in range(1,24)}
micros={}
for row in rows('fotos/microscopia.csv'):
    p=originals/'Dino-lite'/row['arquivo']
    assert hashlib.sha256(p.read_bytes()).hexdigest().upper()==row['sha256']
    key=row['id']
    photo[key]=jpeg(p)
    micros[key]=dict(text=row['marcacao'],view=[float(row[x]) for x in ('giro_graus','centro_x_pct','centro_y_pct','ampliacao')])
parts=[]
for face,ref,x,y,w,h,desc,kind,pics,caption,angle in k.parts:
    a,b=k.mm(x,y)
    c,d=k.mm(w,h)
    parts.append(dict(face=face,id=ref,x=round(a,3),y=round(b,3),w=round(c,3),h=round(d,3),
                      desc=desc,kind=kind,pics=pics.split(','),caption=caption,angle=angle))
nets=[row['Terminais locais'].split(', ') for row in rows('esquema/redes_locais.csv')]
assert all(s in photo for p in parts for s in p['pics'])
assert len(parts)==113 and len(nets)==17 and len(photo)==23+len(micros)
special={16:'XBA1',15:'XBA2',25:'XS4',26:'XS3',27:'XS2'}
pins=[dict(id=special.get(i,f'S{i:02}'),pos=at(*xy),bridge=xy in k.bridge_points) for i,xy in enumerate(k.pins,1)]
for fio in k.fios:
    pin=pins[k.pins.index(fio['pos'])]
    pin['wire']={key:value for key,value in fio.items() if key!='pos'}
    assert fio['photo'] in photo
assert len({p['wire']['name'] for p in pins if 'wire' in p})==3
if __name__=='__main__':
    spec=json.loads(read(base/'lacunas.json'))
    refs={p['id'] for p in parts}
    assert refs==set(spec['individual'])
    assert sorted(refs)==sorted(r for a in spec['areas'] for r in a['refs'])
    assert all(a['focus'] in a['refs'] for a in spec['areas'])
    assert all(l['a'] in refs and l['b'] in refs for l in spec['links'])
    assert all(t.split('.')[0] in refs|set(special.values()) for n in nets for t in n)
    modelo=dict(parts=parts,pins=pins,nets=nets,tracks=[[at(*a) for a in t] for t in k.tracks],
        edge=[k.mm(*xy) for xy in k.outline],holes=[[*k.mm(x,y),d*k.sx] for x,y,d in k.holes],micro=micros,
        icons=json.loads(read(vendor/'icons.json')),**spec)
    head=read(base/'pagina.html').replace('/*STYLE*/',read(base/'estilo.css'))
    for f in ['manrope','plex']:
        head=head.replace('@@'+f+'@@',b64(vendor/(f+'.woff2')))
    license='\n\n'.join(read(p) for p in sorted(vendor.glob('LICENSE-*.txt')))
    head=head.replace('@@creditos@@',html.escape(license))
    head=head.replace('@@dados@@','const D='+js(modelo)+', fotos='+js(photo)+', pdf="'+b64(root/'esquema/Fonte_DM.pdf')+'";')
    head=head.replace('@@codigo@@','\n'.join('<script>\n'+read(base/file).replace('</script','<\\/script')+'\n</script>'
                        for file in ('vendor/three160.min.js','cpu.js','componentes.js','cena.js','app.js')))
    out=root/'Fonte-UDR-3D.html'
    out.write_text(head, encoding='utf8',newline='\n')
    print(out.name,round(out.stat().st_size/1e6,2),'MB',len(parts),'posições,',len(spec['areas']),'áreas,',len(nets),'redes,',len(spec['links']),'hipóteses')
