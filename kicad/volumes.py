"""Volumes ilustrativos para o visualizador do KiCad. Dimensões Z supostas, em mm."""
from math import pi,cos,sin,hypot,atan2
from pathlib import Path

CINZA='676d79'
PRETO='202125'
PRATA='c3c8d0'
OURO='edb727'
AZUL='056dce'
BRANCO='e8e6de'
COBRE='bd6f35'
FITA='f8da45'
CER='af8961'

class Volume:
    def __init__(self):
        self.shapes=['#VRML V2.0 utf8\n# Estudo visual UDR. Alturas estimadas.']

    def extrusao(self, contorno, a,b, cor, eixo='z'):
        assert b>a and len(contorno)>2
        def p(u,v,d):
            x,y,z={'z':(u,v,d),'y':(u,-d,v),'x':(d,u,v)}[eixo]
            return ' '.join(f'{k/2.54:.5f}' for k in (x,y,z))
        n=len(contorno)
        pts=[p(u,v,d) for d in (a,b) for u,v in contorno]
        faces=[list(reversed(range(n))),list(range(n,2*n))]
        for i in range(n):
            j=(i+1)%n
            faces.append([i,j,n+j,n+i])
        rgb=' '.join(f'{int(cor[i:i+2],16)/255:.4f}' for i in (0,2,4))
        idx=', '.join(' '.join(map(str,f))+' -1' for f in faces)
        self.shapes.append('Shape { appearance Appearance { material Material { diffuseColor '+rgb+
            ' specularColor 0.14 0.14 0.14 shininess 0.28 } } geometry IndexedFaceSet { solid TRUE creaseAngle 0.38 coord Coordinate { point [ '+
            ', '.join(pts)+' ] } coordIndex [ '+idx+' ] } }')

    def box(self,w,h,z,cor,x=0,y=0,b=0,r=.07):
        a,c=w/2,h/2
        r=min(r,a*.6,c*.6)
        self.extrusao([(x+u,y+v) for u,v in [(-a,-c+r),(-a+r,-c),(a-r,-c),(a,-c+r),
                     (a,c-r),(a-r,c),(-a+r,c),(-a,c-r)]],b,b+z,cor)

    def rod(self,r,b,t,cor,x=0,y=0,e='z',n=48):
        self.extrusao([(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n)) for i in range(n)],b,t,cor,e)

    def fio(self,path,r,cor):
        # Gira cada cilindro do eixo Z para o segmento entre dois pontos.
        for a,b in zip(path,path[1:]):
            dx,dy,dz=(v-u for u,v in zip(a,b))
            d=hypot(dx,dy)
            eixo=(-dy/d,dx/d,0) if d else (1,0,0)
            rot=' '.join(f'{v:.6f}' for v in (*eixo,atan2(d,dz)))
            origem=' '.join(f'{v/2.54:.5f}' for v in a)
            self.shapes.append(f'Transform {{ translation {origem} rotation {rot} children [')
            self.rod(r,-r*.4,hypot(d,dz)+(r*.4 if b!=path[-1] else 0),cor,n=16)
            self.shapes.append('] }')

    def trilha(self,a,b,w,z,t,cor):
        x,y=a
        u,v=b
        fator=w/2/((u-x)**2+(v-y)**2)**.5
        i,j=(y-v)*fator,(u-x)*fator
        self.extrusao([(x-i,y-j),(u-i,v-j),(u+i,v+j),(x+i,y+j)],z,t,cor)

def overlay(here,face,holes,tracks,pins,bridge_points,sx,sy,verso):
    """Um objeto visual isolado, sem metal condutor e sem conectividade."""
    v=Volume()
    sign=1 if face=='B' else -1
    def coord(x,y):
        return (x-45)*sx,(y-33.75)*sy*sign
    for a,b,d in holes:
        x,y=coord(a,b)
        r=d*sx/2+.43
        pts=[(x+r*cos(i*pi/20),y+r*sin(i*pi/20)) for i in range(41)]
        for h,k in zip(pts,pts[1:]):
            v.trilha(h,k,.8,0,.025,'d29142')
    if face=='B':
        for trajeto in tracks:
            for a,b in zip(trajeto,trajeto[1:]):
                v.trilha(coord(*verso(*a)),coord(*verso(*b)),.55,0,.013,'43765b')
        for a,b in pins:
            x,y=coord(*verso(a,b))
            r=.44 if b<1500 else .85
            if (a,b) in bridge_points:
                v.rod(1.4,.015,.055,'f4b239',x,y,n=24)
            v.rod(r,.02,.39,PRATA,x,y,n=24)
            v.rod(r*.47,.39,.95,PRATA,x,y,n=18)
    pasta=Path(here)/'volumes'
    pasta.mkdir(exist_ok=True)
    (pasta/('desenho_'+face+'.wrl')).write_text('\n'.join(v.shapes)+'\n',encoding='ascii')
    return '(model "$'+'{KIPRJMOD}/volumes/desenho_'+face+'.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'

def model(here,ref,kind,w,h,angle,fios=()):
    if kind=='empty':return ''
    v=Volume()
    box,rod=v.box,v.rod
    if kind=='can':
        r=min(w,h)*.47
        z={'XC1':25,'XC2':20,'XC6':11,'XC3':13,'XC4':13}.get(ref,7)
        dark=ref in ('XC1','XC2','XC6')
        rod(r,0,z-.25,PRETO if dark else 'aeb4be')
        rod(.91*r,z-.25,z,PRATA)
        if dark:
            box(1.65*r,.1,.03,CINZA,b=z)
            box(.1,1.65*r,.03,CINZA,b=z+.04)
        else:
            v.extrusao([(.91*r*cos(i*pi/40),.91*r*sin(i*pi/40)) for i in range(31,70)],z,z+.06,AZUL)
    elif kind=='disc' and ref!='XG1':
        r=w*.46
        for x in (-r*.52,r*.52):rod(.28,0,3.4,PRATA,x)
        rod(r,-h*.39,h*.39,OURO if ref=='MOV1' else AZUL,0,r+2.7,'y')
    elif kind=='trafo':
        box(w*.82,h*.93,2,PRETO)
        box(w*.92,h*.75,19,COBRE,b=2,r=2.2)
        for side in (-1,1):
            box(w*.94,h*.11,19,PRETO,y=side*h*.43,b=2,r=1)
        box(w*.93,h*.93,2.5,'35363a',b=21,r=1.8)
        box(w*.95,h*.54,.35,FITA,b=23.5)
        for i in (-1,1):box(.48,h*.54,21.5,FITA,x=i*w*.47,b=2)
        for fio in fios:
            v.fio(fio['path'],fio['radius'],fio['rgb'])
    elif kind=='coil':
        box(w*.90,h*.96,2,PRETO)
        for i in (-1,1):
            box(w*.9,2,16,PRETO,y=i*(h*.48-1),b=2)
            box(w*.88,3.2,2,PRETO,y=i*(h*.48-1.6),b=18)
            for k in range(9):
                c=i*3.8+.62*(k-4)
                rod(6.6,c-.29,c+.29,COBRE if k%2 else 'a95525',0,10.5,'y',28)
        box(w*.45,h*.96,.26,FITA,x=2.6,b=20)
        box(1.5,h*.65,2,PRETO,x=-w*.38,b=18)
    elif ref=='XBR1':
        box(w*.88,h,11,PRETO,b=2)
        for i in range(4):box(.45,.9,2,PRATA,y=(i-1.5)*5.08)
    elif ref=='XQ1':
        box(w*.8,h*.68,10,PRETO,b=1.6)
        box(w*.80,.74,12,PRATA,b=1.6,y=1.98)
        for i in (-1,0,1):box(.6,.45,1.6,PRATA,x=2.54*i)
    elif kind=='conn':
        if ref=='J1':
            box(w*.83,h*.88,9.5,BRANCO,x=1.1)
            box(4,h*.96,10,'d4d6cc',x=-2)
            for y in (-3.3,3.3):box(2,1.2,3,PRATA,x=-8.2,y=y)
        else:
            box(w,h,4.8,BRANCO,r=.24)
            for k,c in enumerate(['1a1a1a','056863',PRATA,'b12335']):
                box(1,2.7,.24,c,x=(k-1.5)*1.44,b=4.8)
    elif ref=='XL2' or kind=='body' and ref.startswith(('L','PL')):
        box(w*.91,h*.91,6.8 if ref=='XL2' else 2.5,CINZA,r=.13*w)
    elif ref in ('C23','XC5','XF1'):
        box(w*.93,h*.95,{'C23':15,'XC5':12,'XF1':8}[ref],PRETO if ref=='XF1' else 'b6b8b6',r=.4)
    elif kind=='chip':
        z=2.8 if ref=='U8' else 1.25
        box(w*.91,h*.91,z,PRETO,b=.15)
        n={'U4':5,'U8':2,'PU1':10,'U7':2}.get(ref,4)
        for side in [-1,1]:
            for i in range(n):
                if ref=='U7' and side==1 and i==1: continue
                delta=(i+.5)/n-.5 if ref!='U7' or side<0 else 0
                if ref in ('U4','U7','U8'):
                    box(w*.48/n,.9,.37,PRATA,x=w*delta,y=side*h*.53)
                else:
                    box(.85,h*.48/n,.37,PRATA,x=side*w*.51,y=h*delta)
    elif ref=='XG1':
        rod(2.62,0,2.2,'126586',x=-2)
        rod(2.62,0,2.3,'126586',x=2)
    else:
        z=min(w,h)*.48
        col=CER if ref.startswith(('C','PC')) else PRETO
        box(w*.86,h*.86,z,col)
        for i in [-1,1]:
            if h>=w:box(.9*w,h*.16,z+.05,PRATA,y=h*.36*i)
            else:box(w*.16,h*.9,z+.05,PRATA,x=w*.36*i)
    folder=Path(here)/'volumes'
    folder.mkdir(exist_ok=True)
    (folder/(ref+'.wrl')).write_text('\n'.join(v.shapes)+'\n',encoding='ascii')
    return '(model "$'+'{KIPRJMOD}/volumes/'+ref+'.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 '+str(angle)+')))'
