"""Fonte comum para o CAD, os desenhos, o roteiro 3D e a auditoria de ligações.

Sistema de coordenadas em mm, origem superior esquerda da face dos capacitores.
No verso, as coordenadas já estão refletidas. Não inverter novamente no CAD.
"""
from pathlib import Path
import csv
import json
import math
from collections import Counter, defaultdict

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parent
DADOS = BASE / 'dados'
PCB = BASE / 'kicad'
NOME = 'UDR_09'
OUTLINE = [(0,0),(75.5,0),(100,15.7),(100,32.9),(96.4,32.9),(96.1,33.2),
           (96.1,50.7),(96.4,51),(100,51),(100,75),(0,75)]
HOLES = [(5.1,16.65,3.95),(94.98,22.86,2.5),(5.1,70.1,2.55),(94.96,70.12,3.85)]
GRAU = {'+':'cobre aparente', '~':'inferência', '?':'hipótese', '-':'em aberto'}
STAT = {0:'ilha livre', 1:'montado', 2:'montagem a rever', 3:'cobertura'}
FIO = {'A':'T1_WHITE','B':'T1_BLACK','C':'T1_YELLOW'}
EXTRA = dict(PR11='5,6', XSM8='9,16', XSM9='9,16', XSM10='9,16', XSM11='9,16', XSM12='8,17,22')
PINOS = {
    'atq':'1:1 2:2* 3:3* 5:5 A:A* B:B C:Foil',
    'fet':'1:S 2:S 3:S 4:G 5:D 6:D 7:D 8:D',
    'tssop':'DS DG CSN CSP VIN UVLO SS RT AGND FB COMP SLOPE MODE RES PGND LO VCC SW HO BST EP',
    'so10':'P1 P2 P3 P4 P5 P6 P7 P8 P9 P10', 'so8':'P1 P2 P3 P4 P5 P6 P7 P8',
    'sot23':'REF K A', 'dual':'A1 A2 K', 'opto':'A K E C', 'to262':'G D S',
    'bridge':'+ AC1 AC2 -', 'ac':'A B', 'choke':'a b c d', 'cm':'a b c d',
    'plug':'1 2 3 4', 'oblique':'1 2 3 4', 'd':'A K', 'el':'+ -', 'alu':'+ -',
    'spare':'+ -', 'resin':'',
}

def cada(f):
    with f.open(encoding='utf-8-sig', newline='') as h:
        yield from csv.DictReader(h, delimiter=';')

def tab(f, title, rows):
    with f.open('w', encoding='utf-8-sig', newline='') as h:
        w=csv.writer(h,delimiter=';',lineterminator='\n')
        w.writerow(title.split())
        w.writerows(rows)

def terminais():
    soldas = {}
    for row in cada(DADOS/'terminais.csv'):
        k = (row['ref'],row['pino'])
        assert k not in soldas
        soldas[k]=row
    return soldas

SOLDAS=terminais()

def fotos():
    orig={a['referencia']:(a['face'],a['fotos']) for a in cada(ROOT/'kicad/posicoes.csv')}
    orig.update({r:('F' if r=='PR11' else 'B',f) for r,f in EXTRA.items()})
    return orig

def ilhas(r,t,x,y,w,h):
    # SMD. Retorna centro relativo, tamanho da ilha e ângulo horário no plano.
    def p(a,b,s,u,ang=0): return a,b,s,u,ang
    if t=='resin': return []
    if t=='fet':
        # PQ9 tem as fontes à direita. PQ16 à esquerda e PQ17 em cima.
        pad=[p(-2.67,1.27*(k-1.5),1.1,.67) for k in range(4)]
        pad += [p(2.65,1.27*(1.5-k),1.14,.67) for k in range(4)]
        if r=='PQ9': return [p(-a,-b,c,d) for a,b,c,d,_ in pad]
        if r=='PQ17': return [p(-b,a,d,c) for a,b,c,d,_ in pad]
        return pad
    if t=='tssop':
        return [p(-3.29,.65*(4.5-i),1.32,.34) for i in range(10)] + [
            p(3.29,.65*(i-4.5),1.32,.34) for i in range(10)]+[p(0,0,3.18,4.82)]
    if t=='so10':
        return [p((i-2)*1.0,-2.84,.57,1.46) for i in range(5)] + [
            p((2-i)*1.0,2.84,.57,1.46) for i in range(5)]
    if t=='so8':
        return [p(-2.62,1.27*(1.5-i),1.42,.58) for i in range(4)]+[
            p(2.62,1.27*(i-1.5),1.42,.58) for i in range(4)]
    if t=='opto':
        return [p(a*1.27,b*4.64,1.13,1.67) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    if t=='sot23':
        return [p(.95,1,.62,1.01),p(-.95,1,.62,1.01),p(0,-1,.62,1.01)]
    if t=='dual':
        return [p(-.99,2.69,1.24,1.34),p(.99,2.69,1.24,1.34),p(0,-1.31,3.52,3.75)]
    if t=='cm':
        seq=[(-1,-1),(-1,1),(1,-1),(1,1)]
        if r in ['PL2','PL1']: seq=[(-1,1),(-1,-1),(1,1),(1,-1)]
        if r in ['L9','L6']: seq=[(1,1),(1,-1),(-1,1),(-1,-1)]
        return [p(a*w*.36,b*h*.36,w*.30,h*.30) for a,b in seq]
    if t=='alu':
        if r=='PC5': return [p(-3.01,0,2.38,1.8),p(3.01,0,2.38,1.8)]
        d,size=(4.46,3) if r in ('XC3','XC4') else (3.04,2.46)
        if r in ('XC3','XC4'): d=-d
        return [p(0,d,1.87,size),p(0,-d,1.87,size)]
    if t=='spare': return [p(0,2.94,1.9,2.23),p(0,-2.94,1.9,2.23)]
    if t=='block': return [p(-5.6,0,2.88,5.92),p(5.6,0,2.88,5.92)]
    if t=='r45': return [p(1,1,1.26,1.8,45),p(-1,-1,1.26,1.8,45)]
    if t=='l':
        if r=='PL10':return [p(0,-1.82,3.46,1.43),p(0,1.82,3.46,1.43)]
        return [p(1.97,0,1.27,3.28),p(-1.97,0,1.27,3.28)]
    # Número local 1. Posição da ilha ajustada aos traços visíveis.
    inv=r in {'R72','R4','C2','R37','R38','D1','D2','D9','D10','D11',
              'PD16','PD108','PC59','PC60','PC61','PC57',
              'C41','C42','PC6','PC7','PC8','PC9','C34','XSM2','XSM11','PD14','R22','C25','PR30','PR31','PC97','PC17'}
    if t in ('r','d','c','unk'):
        d=max(w,h)
        sw=min(w,h)
        ln=.57 if d<=1.5 else .85 if d<=2.6 else 1.25
        if t=='d' and d>4: ln=1.52
        side=sw+(0.05 if d<=1.5 else .12)
        # 0402, 0603, 0805 e 1206
        off=d*(.36 if d<=1.5 else .39 if d<=2.6 else .422)
        if t=='d': off=d*(.425 if d>2 else .39)
        if inv:off=-off
        return [p(-i*off,0,ln,side) if w>=h else p(0,-i*off,side,ln) for i in (1,-1)]
    return None

def ler():
    parts={}
    photos=fotos()
    for l in (DADOS/'placa.txt').read_text().splitlines():
        if not l.strip() or l.startswith('#'): continue
        if l.startswith('['):
            area=l[1:-1]
            continue
        l,_,nota=l.partition('|')
        r,x,y,w,h,z,pkg,val,*nets=l.split()
        x,y,w,h,z=map(float,(x,y,w,h,z))
        assert r in photos and r not in parts, r
        face,fts=photos[r]
        status = 3 if pkg=='resin' else 2 if r in 'R61 R63 R66 XSM4 XSM5 XSM6 XSM7'.split() else int(z>0)
        angle={'J3':34,'C17':55,'R73':45,'MOV1':12}.get(r,0)
        pos=ilhas(r,pkg,x,y,w,h)
        pins=PINOS.get(pkg,'1 2').split()
        if pkg=='fet':
            s,g,d=nets
            nets=[s,s,s,g,d,d,d,d]
        assert len(pins)==len(nets) and (pos is None or len(pos)==len(nets)),r
        pads=[]
        for i,(pn,net) in enumerate(zip(pins,nets)):
            num,label=pn.split(':') if ':' in pn else (str(i+1),pn)
            assert net[0] in GRAU,(r,net)
            row=SOLDAS.get((r,num))
            if row:
                a,b,size,drill=map(float,(row['x'],row['y'],row['ilha'],row['furo']))
                sx=sy=size
                rot=0
                solda=('S' if row['solda'].isdigit() else '')+row['solda']
            else:
                dx,dy,sx,sy,rot=pos[i]
                a,b,drill,solda=x+dx,y+dy,0,''
            pads.append(dict(num=num,name=label,net=net[1:],grade=net[0],x=round(a,4),y=round(b,4),
                             w=round(sx,4),h=round(sy,4),rot=rot,drill=drill,spot=solda))
        parts[r]=dict(ref=r,stage=area,face=face,x=x,y=y,w=w,h=h,z=z,rot=angle,pkg=pkg,
                      val=val.replace('_',' '),status=status,photos=fts.split(','),note=nota.strip(),pads=pads)
        if pkg=='fet':
            # Face metálica de dreno do DFN H8. É uma extensão do terminal 5,
            # e não um nono terminal independente. Posição no cobre estimada.
            du,dv={'PQ9':(-1,0),'PQ16':(1,0),'PQ17':(0,1)}[r]
            dx,dy=(3.475,4.01) if du else (4.01,3.475)
            parts[r]['aba']=dict(pads[4],x=round(x+.76*du,4),y=round(y+.76*dv,4),
                                 w=dx,h=dy,grade='?',termica=True)
    assert set(parts)==set(photos), set(photos)-set(parts)
    return parts

def areas_de_solda(c):
    return c['pads']+([c['aba']] if 'aba' in c else [])

PECAS=ler()
PADS={r+'.'+p['num']:p for r,c in PECAS.items() for p in c['pads']}
NETS=defaultdict(list)
for id,p in PADS.items():
    if p['net']: NETS[p['net']].append(id)
assert set(NETS['BUS']).isdisjoint(NETS['HOT'])
assert all(len(v)>1 for v in NETS.values()),[i for i,v in NETS.items() if len(v)<2]
def gravar():
    tab(DADOS/'inventario.csv','ref face bloco estado leitura corpo x_mm y_mm larg_mm alt_mm z_mm rot_graus fotos evidencia',
        ([r,c['face'],c['stage'],STAT[c['status']],c['val'],c['pkg'],c['x'],c['y'],c['w'],c['h'],c['z'],c['rot'],
          ','.join(c['photos']),c['note']] for r,c in PECAS.items()))
    tab(DADOS/'pinos.csv','ref.pino nome solda x_mm y_mm furo_mm rede_do_modelo vinculo_local',
        ([key,p['name'],p['spot'],p['x'],p['y'],p['drill'] or '',p['net'],GRAU[p['grade']]] for key,p in PADS.items()))
    tab(DADOS/'redes.csv','rede terminais cobre_aparente inferencias hipoteses',
        ([net,len(ps),*[' '.join(i for i in ps if PADS[i]['grade']==g) for g in '+~?']] for net,ps in sorted(NETS.items())))
    (DADOS/'montagem.json').write_text(json.dumps(dict(outline=OUTLINE,holes=HOLES,parts=PECAS,
        grades=GRAU,states=STAT),ensure_ascii=False,indent=1)+'\n')
    print(len(PECAS),'posições',Counter(STAT[c['status']] for c in PECAS.values()))
    print(len(NETS),'redes',len(PADS),'terminais',Counter(GRAU[p['grade']] for p in PADS.values()))

if __name__=='__main__': gravar()
