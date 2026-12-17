"""Esquema KiCad de seis painéis. Pinos lógicos e encapsulamentos vêm de placa.py."""
from placa import *
import uuid
import shutil

N='122E48'; INK='193D57'; SEA='087672'; LIT='DBE8EF'; BLUE='2469A2'; OCH='B25017'; MUT='4D6474'
BC=['','087672','AA4918','286795','087672','286795','286795']
def q(v):return json.dumps(str(v),ensure_ascii=False)
def key(s):return q(uuid.uuid5(uuid.NAMESPACE_URL,'udr/09/'+str(s)))
def xy(x,y):return f'{1.27*x:.5f} {1.27*y:.5f}'
def color(c):return '(color '+' '.join(map(str,bytes.fromhex(c)))+' 1)'
def stroke(c=N,w=.31):return f'(stroke (width {w}) (type solid) {color(c)})'
def fx(sz=1.68,c=INK,a='',bold=False,hide=False):
    return f'(effects (font (size {sz} {sz}) (bold {"yes" if bold else "no"}) {color(c)})'+(f' (justify {a})' if a else '')+(' (hide yes)' if hide else '')+')'
def pairs(pts):return '(pts '+''.join(f'(xy {xy(*p)})' for p in pts)+')'
def gl(*p,c=N,w=.35):return f'(polyline {pairs(p)} {stroke(c,w)} (fill (type none)))'
def gt(s,x,y,sz=1.36,c=INK,a=''):
    return f'(text {q(s)} (at {xy(x,y)} 0) {fx(sz,c,a,True)})'
def gc(x,y,r,fill=False,c=INK):
    return f'(circle (center {xy(x,y)}) (radius {1.27*r}) {stroke(c,.3)} (fill (type {"outline" if fill else "none"})))'
def box(x,y,c=N,w=.35):return gl((-x,-y),(x,-y),(x,y),(-x,y),(-x,-y),c=c,w=w)
def coil(x,y,d=1,n=4,width=2,vertical=False):
    def point(l,u):
        return xy(x+u,y+l) if vertical else xy(x+l,y+u)
    return ''.join(f'(arc (start {point(i*width,0)}) (mid {point((i+.5)*width,d*width*.48)}) (end {point((i+1)*width,0)}) {stroke()} (fill (type none)))' for i in range(n))

def symbols(kind,pp):
    # Coordenadas de biblioteca em Y positivo para cima.
    h=[(-6,0,0,2),(6,0,180,2)]
    v=[(0,6,270,2),(0,-6,90,2)]
    def simple(g,vert=False,flip=False):
        coords=v if vert else h
        if vert:
            g+=gl((0,4),(0,2.7))+gl((0,-4),(0,-2.7))
        else:
            g+=gl((-4,0),(-2.7,0))+gl((4,0),(2.7,0))
        return g,coords[::-1] if flip else coords
    if kind in ('R','RV','RVinv','MOV','F','NC'):
        if kind=='F':return box(4,1.12)+gl((-4,0),(4,0)),h
        if kind=='NC':return box(4,1.23)+gt('?',0,0),h
        if kind=='R':return box(4,1.03),h
        return (box(1.04,4)+(gl((-2,-2),(-2,-2.9),(2,2.9),(2,2)) if kind=='MOV' else ''), v[::-1] if kind=='RVinv' else v)
    if kind in ('CV','CO','CVinv','CH','C'):
        vert=kind not in ('CH','C')
        g=''
        for s in (-1,1):
            if vert:g+=gl((-2,s*.64),(2,s*.64),w=.48)+gl((0,s*.64),(0,2.7*s))
            else:g+=gl((s*.64,-2),(s*.64,2),w=.48)+gl((s*.64,0),(2.7*s,0))
        if kind=='CO':g+=gt('+',-1.85,2.45,1.7)
        return simple(g,vert,kind=='CVinv')
    if kind in ('D','DL','TVS','DV','DU','D6','TVSV'):
        vert=kind in ('DV','DU','D6','TVSV')
        def f(x,y):return (y,x) if vert else (x,y)
        g=gl(f(-2.7,0),f(2.7,0))+gl(f(-1.64,-1.95),f(-1.64,1.95),f(1.53,0),f(-1.64,-1.95))+gl(f(1.53,-1.95),f(1.53,1.95),w=.48)
        if kind in ('TVS','TVSV'):g+=gl(f(1.53,1.95),f(-1.64,0),f(1.53,-1.95))
        if kind=='D6':return simple(g,True)[0], [v[1],v[1],v[0]]
        return simple(g,vert,kind in ('DL','DV','TVSV'))
    if kind=='L':return coil(-4,0),h
    if kind in ('XL','LCM'):
        dy=14 if kind=='XL' else 9
        k=gl((-5,1),(5,1))+gl((-5,-1),(5,-1))
        for side in [-1,1]:
            yy=dy*side
            k+=gl((-8,yy),(-4,yy))+coil(-4,yy,-side)+gl((4,yy),(8,yy))+gc(-5.6,yy+1.44,.39,True)
        return k,[(-10,dy,0,2),(-10,-dy,0,2),(10,dy,180,2),(10,-dy,180,2)]
    if kind=='J':
        return box(4,18)+gt('A',1,14)+gt('B',1,-14)+gt('CA',0,0,1.9),[(7,14,180,3),(7,-14,180,3)]
    if kind in ('J22','J54'):
        g=box(5,15)+gt('22 V' if kind=='J22' else '54 V',0,0,1.65)
        order=(11,7,-7,-11) if kind=='J22' else (-11,-7,7,11)
        for i,t in enumerate(order):g+=gt(str(i+1),-2.05,t)
        return g,[(-8,t,0,3) for t in order]
    if kind=='BR':
        return box(10,19)+gt('~',-7,14,1.9)+gt('~',-7,-14,1.9)+gt('+',7,14,2)+gt('−',7,-14,2)+gl((0,8),(7,0),(0,-8),(-7,0),(0,8))+gt('CA',0,1.9)+gt('CC',0,-1.9),[(13,14,180,3),(-13,-14,0,3),(-13,14,0,3),(13,-14,180,3)]
    if kind=='T':
        a=gl((-.7,25),(-.7,-20))+gl((.7,25),(.7,-20))
        for x,y,n,step,side in [(-4,11,5,2,-1),(-4,1,5,2,-1),(-4,-17,5,2,-1),(4,1,5,4,1)]:
            a+=coil(x,y,-side,n,step,True)
        for x,y,lab in [(-4,21,'5'),(-4,1,'3'),(-4,-7,'2'),(-4,-17,'1'),(4,21,'A'),(4,1,'B')]:
            s=1 if x>0 else -1
            a+=gl((x,y),(s*11,y))+gt(lab,s*8.6,y+1.7)
            if lab in ['A','3','2']:a+=gc(s*5.9,y+1.27,.48,True)
        a+=gl((-4,11),(-8,11))+gt('4',-9.7,11)+gc(-5.9,12.27,.48,True)
        a+=gl((-2,-5),(-2,-25),(-11,-25))+gt('C',-8.6,-23.3)
        a+=gt('16',-7.2,6.1,1.2)+gt('15',-7.2,16,1.2)+gt('3 esp.',-9,-12,1.13)+gt('4 esp.',9,11,1.24)
        return a,[(-14,-17,0,3),(-14,-7,0,3),(-14,1,0,3),(-14,21,0,3),(14,21,180,3),(14,1,180,3),(-14,-25,0,3)]
    if kind in ('Q','QL','QD','QH'):
        def at(x,y):
            if kind=='QD':return -y,x
            if kind=='QH':return y,x
            return x,y
        def path(*p):return gl(*(at(*t) for t in p))
        g=path((-4,0),(-2,0))+path((-2,2.95),(-2,-2.95))+path((0,4),(0,2.6),(-.72,2.6))+path((0,-4),(0,-2.6),(-.72,-2.6))
        for i in (-1,0,1):g+=path((-.72,i*2.48-.68),(-.72,i*2.48+.68))
        g+=path((-.72,0),(0,0),(0,-2.6))+path((0,-2.6),(2.5,-2.6),(2.5,2.6),(0,2.6))
        g+=path((1.57,-1),(3.43,-1),(2.5,1),(1.57,-1))+path((1.48,1),(3.52,1))
        for label,pt in zip('GDS',[(-3.6,1.45),(1.9,4.23),(1.9,-4.23)]):g+=gt(label,*at(*pt),1.16)
        gate=(-6,0,0,2) if kind in ('Q','QL') else (0,-6,90,2)
        src=(0,-6,90,2) if kind in ('Q','QL') else h[1 if kind=='QD' else 0]
        dr=(0,6,270,2) if kind in ('Q','QL') else h[0 if kind=='QD' else 1]
        return g,([gate,dr,src] if kind=='Q' else [src]*3+[gate]+[dr]*4)
    if kind=='OP':
        g=box(12,9)+gl((0,7),(0,-7),c=MUT)+gl((12,6),(7,6),(7,-6),(12,-6))+gl((5,2),(9,2),(7,-2),(5,2))+gl((5,-2),(9,-2))
        g+=gl((-12,-6),(-8,-6),(-5,-2))+gl((-12,6),(-8,6),(-5,2))+gl((-5,-4),(-5,4),w=.54)
        for t in [-1,2]:g+=gl((3.5,t),(-2,t-1),(-.9,t-.2))+gl((-2,t-1),(-.7,t-1.35))
        for a,x,y in [('E',-10,-4),('C',-10,4),('A',10,4),('K',10,-4)]:g+=gt(a,x,y,1.08)
        return g,[(15,6,180,3),(15,-6,180,3),(-15,-6,0,3),(-15,6,0,3)]
    if kind=='REF':
        return gl((-7,0),(0,0))+gl((0,-5),(0,5))+gl((-3,-2.6),(3,-2.6),(0,2.6),(-3,-2.6))+gl((-3,1.5),(-3,2.6),(3,2.6),(3,3.7))+gt('R',-5,1.6)+gt('K',-2,4.5)+gt('A',-2,-4.5),[(-10,0,0,3),(0,8,270,3),(0,-8,90,3)]
    if kind=='RS':return box(11,4,c=BLUE)+gt('XG1',0,0,1.46,BLUE),[]
    if kind in ('U4','U9','PU1'):
        qty={'U4':5,'U9':4,'PU1':10}[kind]
        sp=6 if qty==10 else 8 if qty==4 else 7
        Y=(qty-1)*sp/2
        x=16 if qty==10 else 12
        g=box(x,Y+4)+gl((-x+1,Y+.8),(-x+1,Y+2.8),(-x+3.1,Y+2.8),c=SEA,w=.57)
        pins=[]
        for i in range(qty*2):
            side=-1 if i<qty else 1
            ypos=round(Y-sp*i if side<0 else -Y+sp*(i-qty))
            pins.append((side*(x+3),ypos,0 if side<0 else 180,3))
            g+=gt(str(i+1),side*(x-2),ypos,1.04,MUT)
            if kind!='U9':g+=gt(pp[i]['name'],side*(x-4.35),ypos,1.29,N,'left' if side<0 else 'right')
        if kind=='PU1':
            g+=gt('21  EP',0,-Y-2.2,1.18,MUT)
            pins+=[(0,-Y-7,90,3)]
        if kind=='U9':g+=gt('LIVRE',0,0,1.72,OCH)
        return g,pins
    raise ValueError(kind)

def standard(d):
    return dict(r='R',r45='R',c='C',d='D',l='L',cm='LCM',resin='RS',alu='CO',el='CO',
                block='L',film='CV',unk='NC',spare='CO',dual='D6',to262='Q',opto='OP',
                sot23='REF',so10='U4',so8='U9',tssop='PU1',ac='J',atq='T',fuse='F',disc='MOV',
                bridge='BR',choke='XL',plug='J54',oblique='J22',ycap='C')[d['pkg']]

items=[]; library={}; comps={}; hits={}; connected=set()
def add(s):
    items.append(f'({s} (uuid {key("obj"+str(len(items)))}))')
def loc(x,y):return x+OX,y+OY
def note(x,y,s,sz=1.66,c=INK,a='left',bold=False):
    add(f'text {q(s)} (exclude_from_sim yes) (at {xy(*loc(x,y))} 0) {fx(sz,c,a,bold)}')
def line(*points,c=LIT,w=.32):
    add(f'polyline {pairs([loc(*p) for p in points])} {stroke(c,w)} (fill (type none))')
def area(num,title,sub):
    global OX,OY
    OX=9+327*((num-1)%2)
    OY=8+153*((num-1)//2)
    c=BC[num]
    line((0,0),(317,0),(317,143),(0,143),(0,0),c='BDCED7')
    line((0,0),(52,0),c=c,w=1.12)
    note(6,7,f'0{num}',3.94,c,'left',True)
    note(19,7,title,3.08,N,'left',True)
    note(19,13,sub,1.56,MUT)
    note(311,6,'UDR   /   11-03259-07     +     R09',1.53,c,'right',True)
    note(311,12,'ESTUDO  •  NÃO FABRICAR',1.32,MUT,'right')
    line((5,18),(312,18),w=.4)
    line((5,134),(312,134),w=.38)
    note(6,138.65,'Ligação proposta. As redes incluem trechos ocultos. Um X isolado indica terminal sem atribuição no modelo.',1.36,MUT)
    note(311,138.65,'FONTE INTERNA     /     '+str(num)+' DE 6',1.33,c,'right',True)
def sec(x,y,w,t):
    line((x,y+2.65),(x+w,y+2.65),c=LIT,w=.43)
    note(x,y,t,1.53,BC[(OY-8)//153*2+(OX-9)//327+1],'left',True)
def component(r,x,y,k='',dx=0,dy=-5,align='',size=1.53,sep=2.9):
    assert r not in comps, r
    d=PECAS[r]; pp=d['pads']
    k=k or standard(d)
    g,pins=symbols(k,pp)
    assert len(pins)==len(pp),(k,r)
    if k not in library:
        ptxt=''
        for pad,(a,b,angle,length) in zip(pp,pins):
            ptxt+=f'(pin passive line (at {xy(a,b)} {angle}) (length {length*1.27}) (name "~" {fx(1)}) (number {q(pad["num"])} {fx(1)}))'
        library[k]=f'''(symbol "UDR09:{k}" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes))
          (exclude_from_sim yes) (in_bom yes) (on_board yes)
          (property "Reference" "X" (at 0 0 0) {fx()})
          (property "Value" {q(k)} (at 0 0 0) {fx()})
          (symbol "{k}_0_1" {g}) (symbol "{k}_1_1" {ptxt}))'''
    x0,y0=loc(x,y)
    pinlines=''
    for pad,(a,b,angle,_) in zip(pp,pins):
        kpad=r+'.'+pad['num']
        xx,yy=x+a,y-b
        hits[kpad]=(xx,yy,angle)
        pinlines+=f'(pin {q(pad["num"])} (uuid {key(kpad)}))'
    val=d['val'] if d['status'] in (1,3) else 'DNP' if d['status']==0 else 'Mont.?'
    props=''
    for i,(field,value) in enumerate([('Reference',r),('Value',val),('Footprint','UDR09:'+r),
            ('Evidência',d['note']),('Fotos',', '.join(d['photos'])),('Status',STAT[d['status']]),
            ('Atribuições',' '.join(p['num']+p['grade']+p['net'] for p in pp))]):
        c=N if i==0 else OCH if d['status']!=1 or '?' in value else MUT
        props+=f'(property {q(field)} {q(value)} (at {xy(x0+dx,y0+dy+i*sep)} 0) {fx(size if i==0 else size*.90,c,align,i==0,i>=2 or k=="RS")})'
    items.append(f'''(symbol (lib_id "UDR09:{k}") (at {xy(x0,y0)} 0) (unit 1)
      (exclude_from_sim yes) (in_bom {"no" if r=="XG1" else "yes"}) (on_board yes)
      (dnp {"yes" if d["status"] in (0,2) else "no"}) (uuid {key(r)}) {props}{(" "+pinlines) if pinlines else ""}
      (instances (project "{NOME}" (path "/{key('root')[1:-1]}" (reference "{r}") (unit 1)))))''')
    comps[r]=(x,y)
    for pad in pp:
        if not pad['net']:
            pid=r+'.'+pad['num']
            add(f'no_connect (at {xy(*loc(*hits[pid][:2]))})')
            connected.add(pid)
def pt(s):
    if type(s)==str:
        connected.add(s)
        return hits[s][:2]
    return s
def wire(*a):
    pts=[pt(s) for s in a]
    ns={PADS[s]['net'] for s in a if type(s)==str}
    assert len(ns)<=1,(a,ns)
    for l,r in zip(pts,pts[1:]):
        if l==r:continue
        assert l[0]==r[0] or l[1]==r[1],(l,r,a)
        add(f'wire {pairs([loc(*l),loc(*r)])} (stroke (width 0) (type default))')
def dot(*points):
    for p in points:
        add(f'junction (at {xy(*loc(*pt(p)))}) (diameter 0) (color 0 0 0 0)')
def label(net,x,y,side=1,sz=1.38):
    add(f'label {q(net)} (at {xy(*loc(x,y))} {0 if side>0 else 180}) {fx(sz,N,"left bottom" if side>0 else "right bottom")}')
def tag(pin,dr=None,dist=3,sz=1.34,side=None):
    x,y,a=hits[pin]
    if not PADS[pin]['net']: return
    a=dr if dr!=None else a
    dx,dy={0:(-1,0),90:(0,1),180:(1,0),270:(0,-1)}[a]
    pos=(x+dist*dx,y+dist*dy)
    wire(pin,pos)
    label(PADS[pin]['net'],*pos,side or (-1 if dx<0 else 1),sz)
def tags(r,**kw):
    for p in PECAS[r]['pads']:tag(r+'.'+p['num'],**kw)
def bank(rows,x,y,dx=53,dy=12):
    for j,row in enumerate(rows):
        for i,r in enumerate(row.split()):
            if r=='_':continue
            part=PECAS[r]
            component(r,x+dx*i,y+dy*j,dx=0,dy=-3.9,size=1.40,sep=7.65)
            tags(r,sz=1.21,dist=2)
def vert(r,x,mid,t,b,k='CV',dx=3.5,dy=-1.6,sz=1.46,inv=False):
    component(r,x,mid,k,dx,dy,'left' if dx>0 else 'right',sz)
    a,bp=(r+'.1',r+'.2') if not inv else (r+'.2',r+'.1')
    wire((x,t),a)
    wire(bp,(x,b))
def rail(a,b,y,*xs):
    wire(a,*[(x,y) for x in xs],b)
    if xs:dot(*[(x,y) for x in xs])
def save():
    assert set(comps)==set(PECAS),set(PECAS)-set(comps)
    for p in set(PADS)-connected:
        # Pinos do mesmo grupo de um DFN têm o mesmo ponto no símbolo.
        assert any(a in connected and p.split('.')[0]==a.split('.')[0] and hits[a]==hits[p] and PADS[a]['net']==PADS[p]['net'] for a in hits),p
    libtxt='\n'.join(library.values())
    out=f'''(kicad_sch (version 20250114) (generator "udr09") (uuid {key('root')}) (paper "A1")
    (title_block (title "UDR | Fonte interna 11-03259-07") (rev "09")
       (comment 1 "Estudo de engenharia reversa. Hipóteses sem validação física."))
    (lib_symbols {libtxt})
    {chr(10).join(items)}
    (sheet_instances (path "/" (page "1"))) (embedded_fonts no))
'''
    PCB.mkdir(exist_ok=True)
    (PCB/(NOME+'.kicad_sch')).write_text(out)
    (PCB/'UDR09.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator "udr09")\n'+libtxt.replace('"UDR09:','"')+'\n)\n')
    (PCB/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "UDR09") (type "KiCad") (uri "${KIPRJMOD}/UDR09.kicad_sym") (options "") (descr "Símbolos locais")))\n')
    shutil.copy(ROOT/'esquema/SemMoldura.kicad_wks',PCB)
    template=json.loads((ROOT/'esquema/Fonte_DM.kicad_pro').read_text())
    template['meta']['filename']=NOME+'.kicad_pro'
    (PCB/(NOME+'.kicad_pro')).write_text(json.dumps(template,indent=2)+'\n')
    print(len(comps),'símbolos ·',len(library),'modelos de símbolo')
