"""Encapsulamentos locais e PCB do estudo. Não emite arquivos de fabricação."""
from placa import *
from esquema import key,q
from math import sin,cos,pi
import os
LIB=PCB/'UDR09.pretty'
TABELA={n:k for k,n in enumerate(sorted(NETS),1)}
def livre(r,n):
    return f'unconnected-({r}-Pad{n})'
for nk,pp in PADS.items():
    if not pp['net']: TABELA[livre(*nk.split('.'))]=len(TABELA)+1
def net(n):
    return f'(net {TABELA[n]} "{n}")' if n.startswith('unconnected-') else f'(net {TABELA[n]} "/{n}")'
def uid(k):
    return '(uuid '+key('pcb/'+k)+')'
def stroke(s):return f'(stroke (width {s}) (type solid))'
def coord(x,y):
    return f'{x:.5f} {y:.5f}'
def absolute(x,y):
    return coord(98.5+x,67.5+y)
def face(f):return f'"{f}.Cu"'
def font(v,back=False):
    return f'(effects (font (size {v:.4f} {v:.4f}) (thickness {v*.151:.4f}))'+(' (justify mirror)' if back else '')+')'
def outline(c):
    w,h=c['w']*.5,c['h']*.5
    t=c['rot']*pi/180
    if c['pkg'] in ('el','disc','ycap','resin'):
        pts=[(w*cos(i*pi/20),h*sin(i*pi/20)) for i in range(40)]
    else:
        a=min(w*.27,h*.27,.5)
        pts=[(-w,-h+a),(-w+a,-h),(w,-h),(w,h),(-w,h)]
    return [(x*cos(t)-y*sin(t),x*sin(t)+y*cos(t)) for x,y in pts]

def make(c,lib):
    r=c['ref']; x,y=c['x'],c['y']
    smd=not any(p['drill'] for p in c['pads'])
    f='F' if lib else c['face']
    # No KiCad, a virada de uma ilha da biblioteca para B.Cu reflete Y.
    flip=-1 if lib and c['face']=='B' else 1
    def u(k):return uid(r+'/'+k) if not lib else ''
    pos=f'(version 20241229) (generator "udr09") (layer "F.Cu")' if lib else f'(layer {face(f)}) {u("fp")} (at {absolute(x,y)})'
    a=[f'(footprint "{r if lib else "UDR09:"+r}" {pos}']
    a.append(f'(descr {q("R09 • "+STAT[c["status"]]+" • "+c["note"])})')
    if not lib:
        a.append(f'(path "/{key(r)[1:-1]}") (sheetname "/") (sheetfile "{NOME}.kicad_sch")')
    if r=='XG1':
        a.append('(attr exclude_from_bom exclude_from_pos_files)')
    else:
        a.append('(attr '+('smd' if smd else 'through_hole')+(' dnp' if c['status'] in (0,2) else '')+')')
    val=c['val'] if c['status'] in (1,3) else 'DNP' if c['status']==0 else 'Mont.?'
    size=min(1.1,max(.25,.8*max(c['w'],c['h'])/(1.1*len(r))))
    rot=90 if c['h']>1.3*c['w'] else 0
    for fld,v in [('Reference','REF**' if lib else r),('Value',val)]:
        a.append(f'(property "{fld}" {q(v)} (at 0 0 {rot}) (layer "{f}.Fab") '+('' if fld=='Reference' else '(hide yes)')+f' {u(fld)} {font(size,f=="B")})')
    if not lib:
        for field,v in [('Evidência',c['note']),('Fotos',', '.join(c['photos'])),('Status',STAT[c['status']]),
                    ('Atribuições',' '.join(p['num']+p['grade']+p['net'] for p in c['pads']))]:
            a.append(f'(property {q(field)} {q(v)} (at 0 0 0) (layer "{f}.Fab") (hide yes) {u(field)} {font(.75,f=="B")})')
    pts=outline(c)
    for i,((x1,y1),(x2,y2)) in enumerate(zip(pts,pts[1:]+pts[:1])):
        a.append(f'(fp_line (start {coord(x1,y1*flip)}) (end {coord(x2,y2*flip)}) {stroke(.09)} (layer "{f}.Fab") {u("b"+str(i))})')
    for p in areas_de_solda(c):
        n=p['num']; netdesc='' if lib else net(p['net'] or livre(r,n))
        if p['drill']:
            form='rect' if p['spot'] in ('S19','S29','S28') else 'circle'
            shape=f'thru_hole {form}'
            more=f'(drill {p["drill"]}) (layers "*.Cu" "*.Mask")'
        else:
            shape='smd roundrect'
            more=f'(layers "{f}.Cu" "{f}.Paste" "{f}.Mask") (roundrect_rratio 0.12)'
        a.append(f'(pad "{n}" {shape} (at {coord(p["x"]-x,(p["y"]-y)*flip)} {-p["rot"]*flip}) (size {coord(p["w"],p["h"])}) {more} {netdesc} {u("aba" if p.get("termica") else "pad"+n)})')
    if c['status'] in (1,3):
        a.append('(model "$'+'{KIPRJMOD}/volumes/'+r+'.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
    return '\n'.join(a)+'\n)\n'

def placa(caminhos=None):
    LIB.mkdir(parents=True,exist_ok=True)
    (PCB/'fp-lib-table').write_text('(fp_lib_table (version 7) (lib (name "UDR09") (type "KiCad") (uri "${KIPRJMOD}/UDR09.pretty") (options "") (descr "Geometria fotografada e estimada da fonte")))\n')
    a=['''(kicad_pcb (version 20241229) (generator "udr09")
    (general (thickness 1.6)) (paper "A4")
    (title_block (title "UDR • 11-03259-07 | Hipótese de interligação") (rev "09")
       (comment 1 "Não fabricar. Sem validação dimensional, térmica, elétrica ou de isolamento."))
    (layers
      (0 "F.Cu" signal) (2 "B.Cu" signal)
      (9 "F.Adhes" user "F.Adhesive") (11 "B.Adhes" user "B.Adhesive")
      (13 "F.Paste" user) (15 "B.Paste" user)
      (5 "F.SilkS" user "F.Silkscreen") (7 "B.SilkS" user "B.Silkscreen")
      (1 "F.Mask" user) (3 "B.Mask" user)
      (17 "Dwgs.User" user "Traços por fotografia")
      (19 "Cmts.User" user "Observações")
      (21 "Eco1.User" user "Soldas numeradas")
      (23 "Eco2.User" user "Contornos de cobre")
      (25 "Edge.Cuts" user) (27 "Margin" user)
      (31 "F.CrtYd" user "F.Courtyard") (29 "B.CrtYd" user "B.Courtyard")
      (35 "F.Fab" user) (33 "B.Fab" user))
    (setup (pad_to_mask_clearance 0))
    (net 0 "")''']
    a.extend(net(n) for n in TABELA)
    def text(s,x,y,sz=.8,layer='Cmts.User',angle=0):
        a.append(f'(gr_text {q(s)} (at {absolute(x,y)} {angle}) (layer "{layer}") {uid("note"+s+str(x))} {font(sz,layer.startswith("B."))})')
    def seg(p1,p2,lay,w,k):
        a.append(f'(gr_line (start {absolute(*p1)}) (end {absolute(*p2)}) {stroke(w)} (layer "{lay}") {uid(k)})')
    def ring(x,y,r,lay,w,k):
        a.append(f'(gr_circle (center {absolute(x,y)}) (end {absolute(x+r,y)}) {stroke(w)} (fill none) (layer "{lay}") {uid(k)})')
    for i,(l,r) in enumerate(zip(OUTLINE,OUTLINE[1:]+OUTLINE[:1])):seg(l,r,'Edge.Cuts',.1,'ext'+str(i))
    for i,(x,y,d) in enumerate(HOLES):
        ring(x,y,d/2,'Edge.Cuts',.1,'h'+str(i))
        for f in ('F','B'):
            ring(x,y,d/2+.67,f+'.Mask',.96,f+'ring'+str(i))
    text('UDR  /  11-03259-07    +    ESTUDO DE ENGENHARIA REVERSA    •    09',50,-9,1.66)
    text('As duas faces são propostas de conexão. A camada de desenho destaca os eixos extraídos das fotos.',50,-5,1)
    text('Não fabricar ou energizar. Dimensões, ordem dos chicotes e isolamento sem validação.',50,80,1.2)
    import legendas
    for name,x,y,w,h,*angle in legendas.verso():
        text(name,x,y,max(.80,min(h*.92,w/len(name))), 'B.SilkS',180-(angle or [0])[0])
    for name,x,y,w,h in legendas.frente():
        text(name,x,y,max(.80,min(h*.92,w/len(name))), 'F.SilkS',180)
    text('R09   /   ESTUDO',53,27.34,.84,'F.SilkS',180)
    for row in SOLDAS.values():
        x,y=map(float,(row['x'],row['y']))
        idx=row['solda']
        spot=('S' if idx.isdigit() else '')+idx
        text(spot,x,y,.36 if y<15 else .58,'Eco1.User')
        if spot=='S34':ring(x,y,1.3,'Eco1.User',.15,'mark34')
    for r,c in PECAS.items():
        a.append(make(c,False))
        (LIB/(r+'.kicad_mod')).write_text(make(c,True))
    if caminhos:
        for i,track in enumerate(caminhos['tracks']):
            f,n,w,p1,p2,orig=track
            a.append(f'(segment (start {absolute(*p1)}) (end {absolute(*p2)}) (width {w}) (layer {face(f)}) (net {TABELA[n]}) {uid("tr"+str(i))})')
            if orig=='foto':seg(p1,p2,'Dwgs.User',.13,'f'+str(i))
        for i,(x,y,n,d,h) in enumerate(caminhos['vias']):
            a.append(f'(via (at {absolute(x,y)}) (size {d}) (drill {h}) (layers "F.Cu" "B.Cu") (net {TABELA[n]}) {uid("v"+str(i))})')
        for i,(f,n,pts) in enumerate(caminhos.get('planes',[])):
            path=' '.join('(xy '+absolute(*p)+')' for p in pts)
            a.append(f'(zone (net {TABELA[n]}) (net_name "/{n}") (layer {face(f)}) {uid("zone"+str(i))} (hatch edge 0.5) (priority {i+1}) (connect_pads yes (clearance 0.32)) (min_thickness 0.24) (filled_areas_thickness no) (fill yes (thermal_gap 0.45) (thermal_bridge_width 0.45)) (polygon (pts {path})))')
            for j,(p1,p2) in enumerate(zip(pts,pts[1:]+pts[:1])):
                seg(p1,p2,'Eco2.User',.11,f'pol{i}/{j}')
    a.append(')\n')
    (PCB/(NOME+'.kicad_pcb')).write_text('\n'.join(a))
    print(len(PECAS),'encapsulamentos.',len(PADS),'terminais.',sum('aba' in c for c in PECAS.values()),'extensões de dreno.')

if __name__=='__main__':
    obj=DADOS/'roteamento.json'
    placa(json.loads(obj.read_text()) if obj.exists() else None)
