"""Camadas da placa, cobre exportado pelo KiCad, terminais, solda e serigrafia."""
import re
from shapely.affinity import rotate
from malhas import *

def pos(x,y):return x-50,37.5-y
def local(d,p):return p['x']-d['x'],(d['y']-p['y'])*(1 if d['face']=='F' else -1)
def plano_placa(scene):
    board=Polygon([pos(x,y) for x,y in OUTLINE])
    drills=[(x,y,d) for x,y,d in HOLES]
    for p in PADS.values():
        if p['drill']:drills.append((p['x'],p['y'],p['drill']))
    info=json.loads((DADOS/'roteamento.json').read_text())
    for x,y,n,d,h in info['vias']:drills.append((x,y,h))
    cut=unary_union([Point(*pos(x,y)).buffer(dr/2,quad_segs=15 if dr>2 else 6) for x,y,dr in drills])
    raw=board.difference(cut)
    scene.obj('PCI','base')
    scene.put(geometry(raw,-1.6,1.6),'laminado')
    source=(PCB/(NOME+'.kicad_pcb')).read_text()
    fills=defaultdict(list)
    for layer,xy in re.findall(r'\(filled_polygon\s+\(layer "([FB])\.Cu"\)\s+\(pts\s+((?:\(xy [\d.-]+ [\d.-]+\)\s*)+)\)',source):
        points=[(float(x)-148.5,105-float(y)) for x,y in re.findall(r'\(xy ([\d.-]+) ([\d.-]+)\)',xy)]
        fills[layer].append(Polygon(points).buffer(0))
    assert all(len(fills[f])>3 for f in 'FB'), 'Preencha as zonas no KiCad antes de gerar a placa'
    for f,n,w,a,b,_ in info['tracks']:
        from shapely.geometry import LineString
        fills[f].append(LineString([pos(*a),pos(*b)]).buffer(w*.5,quad_segs=5))
    for face in 'FB':
        a=face=='F'
        def add_plane(poly,z,material):
            g=geometry(poly,z if a else -1.6-z)
            if not a:
                v,t,n=g
                g=v,t[:,::-1],-n
            scene.put(g,material)
        scene.obj('PCI','face_'+face)
        add_plane(raw,.003,'mascara')
        copper=unary_union(fills[face]).difference(cut).intersection(board)
        add_plane(copper,.019,'trilha')
        scene.obj('PCI','furos_'+face)
        if not a: scene.place([0,0,-1.6],[180,0,0])
        for x,y,diam in HOLES:
            px,py=pos(x,y)
            py=py if a else -py
            r=diam*.5
            scene.turn([(r,-.81),(r,.02),(r+.11,.07),(r+.92,.07),(r+1,.05),(r+1,.0)],'ouro',px,py,n=56,fill=False)
        for x,y,_,d,h in info['vias']:
            px,py=pos(x,y)
            py=py if a else -py
            scene.turn([(h/2,-.82),(h/2,.024),(h/2+.026,.058),(d/2,.058),(d/2,.015)],'ilha',px,py,n=12,fill=False)
    for r,d in PECAS.items():
        for pad in areas_de_solda(d):
            x,y=pos(pad['x'],pad['y'])
            if pad['drill']:
                scene.obj('Terminais','solda_'+r)
                chip=pad['w']/2
                length=.52 if r in ('J3','XJ2') else 1.33 if r=='T1' else .92
                phi=pad['drill']*.39
                scene.turn([(chip*.8,-1.64),(chip,-1.59),(chip,.04),(chip*.83,.065)],'estanho',x,y,n=20)
                scene.place((x,y,-1.6),[180,0,0])
                scene.cyl(phi,length+.37,'estanho',b=-.06,n=18,bevel=.055)
                scene.turn([(chip,.04),(chip*.94,.118),(chip*.8,.235),(chip*.66,.33),(phi*1.18,length*.75),(phi,length)],'solda',n=24)
            else:
                scene.obj('Terminais','ilha_'+r)
                scene.place((x,y,0.024) if d['face']=='F' else (x,y,-1.624),[0,0,-pad['rot']] if d['face']=='F' else [180,0,-pad['rot']])
                scene.box(pad['w'],pad['h'],.086,'estanho' if d['status']==1 else 'ouro',r=.086,bevel=.03,n=3)
                if d['status'] in (2,0):
                    scene.box(pad['w']*.86,pad['h']*.83,.09,'solda',b=.083,r=.11,bevel=.039)
    seda(scene)

def seda(b):
    # A marca parcial ou inexistente no original não é completada por adivinhação.
    import legendas
    for r,d in PECAS.items():
        if r.startswith('X') or r in ('T1','C23','MOV1','C17'):continue
        if d['face']=='B' and d['w']>1.4 and d['h']>1.4 and d['status']!=2:
            if r in ('U4','PU1','U9','U7','U8'):continue
            x,y=pos(d['x'],d['y'])
            b.obj('PCI','seda_B')
            b.place((x,y,-1.625),[180,0,0])
            w=d['w']/2+.2;h=d['h']/2+.2
            # Barras curtas fora das ilhas.
            if w>h:
                for k in (-1,1): b.box(2*w,.096,.01,'seda',y=k*(h+.05),r=.023,bevel=0,n=2)
            else:
                for k in (-1,1): b.box(.096,2*h,.01,'seda',x=k*(w+.05),r=.023,bevel=0,n=2)
    b.obj('PCI','seda_B')
    b.place((0,0,-1.629),[180,0,0])
    for name,x,y,w,h,*a in legendas.verso():
        b.label(name,x-50,y-37.5,0,w,h,'seda',[0,0,a[0] if a else 0])
    for r in ('U4','PU1','U8','D6','D9','D10','PD108','PD16','PD15'):
        d=PECAS[r]
        p=d['pads'][-1] if r.startswith('D') or r.startswith('PD') else d['pads'][0]
        b.cyl(.235,.022,'seda',p['x']-50-.81,p['y']-37.5-.4,n=14)
    b.obj('PCI','seda_F')
    for name,x,y,w,h in legendas.frente():
        b.label(name,*pos(x,y),.036,w,h,'seda',[0,0,180])
    # A etiqueta não contém um QR funcional ou um número de série reconstruído.
    b.box(8.32,9.83,.09,'papel',-19.2,-30.6,.05,.1,n=2)
    b.label('113-03259-12',-19.2,-28.27,.154,7.48,.65,'preto')
    b.label('R09',-19.2,-31.49,.154,4.46,1.64,'preto')
    b.label('MODELO',-19.2,-33.84,.154,4.63,.56,'preto')
