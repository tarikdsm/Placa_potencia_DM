"""Traçados do verso, complementos funcionais e roteamento das hipóteses residuais.
Cada segmento carrega procedência. O algoritmo só interliga nós já especificados.
"""
import ctypes as ct
import subprocess
from itertools import combinations
from placa import *

BUILD=ROOT/'.local'/'r09'
BUILD.mkdir(parents=True,exist_ok=True)
OBJ=BUILD/'busca.so'
CPP=Path(__file__).with_name('busca.cpp')
if not OBJ.exists() or CPP.stat().st_mtime>OBJ.stat().st_mtime:
    subprocess.run(['g++','-std=c++17','-O3','-fPIC','-shared',str(CPP),'-o',str(OBJ)],check=True)
lib=ct.CDLL(str(OBJ))
I=ct.c_int;D=ct.c_double;P=ct.POINTER(D)
lib.route.argtypes=[P,I,I,I,D,D,I,D,D,I,D,P,I,I]
lib.route.restype=I
NUM={n:i+1 for i,n in enumerate(NETS)}
PRIMARY=set('AC_A AC_B AC_F AC_X AC_Y DESC BUS HOT HV_START R58_59 PART DRENO CS_PRI CLAMP G_PRI AUX AUX_R VCC_PRI OPTO_FB OPTO_E SNS SNS_F G_CTRL'.split())
BOTH=3
def xy(n):return (PADS[n]['x'],PADS[n]['y']) if isinstance(n,str) else n
def layer(p):return BOTH if PADS[p]['drill'] else {'F':1,'B':2}[PECAS[p.split('.')[0]]['face']]
def dist(a,b):return math.hypot(xy(a)[0]-xy(b)[0],xy(a)[1]-xy(b)[1])

class Model:
    def __init__(self):
        self.tracks=[]
        self.vias=[]
        self.planes=[]
        self.groups={p:p for p in PADS}
        self.objs=[]
        self.failed=[]
        self.proofs=[]
        for a,b in zip(OUTLINE,OUTLINE[1:]+OUTLINE[:1]):
            self.objs.append((1,3,*a,*b,.285,0))
        for x,y,d in HOLES:self.objs.append((2,3,x,y,x,y,d*.5+.69,0))
        for k,p in PADS.items():
            x,y=xy(k)
            idx=NUM.get(p['net'],0)
            if p['drill']>0:
                self.objs.append((2,3,x,y,x,y,p['w']*.5+(0.33 if p['spot'] in ['S19','S29','S28'] else 0),idx))
            elif p['rot']:
                self.objs.append((2,layer(k),x,y,x,y,math.hypot(p['w'],p['h'])*.5,idx))
            else:
                self.objs.append((0,layer(k),x-p['w']/2,y-p['h']/2,x+p['w']/2,y+p['h']/2,0,idx))
        for c in PECAS.values():
            if 'aba' not in c:continue
            p=c['aba']
            x,y,w,h=p['x'],p['y'],p['w']/2,p['h']/2
            self.objs.append((0,1,x-w,y-h,x+w,y+h,0,NUM[p['net']]))
    def root(self,p):
        while self.groups[p]!=p:p=self.groups[p]
        return p
    def join(self,p,q):
        assert PADS[p]['net']==PADS[q]['net'],(p,q)
        self.groups[self.root(q)]=self.root(p)
    def via(self,n,p,d=.68,h=.32):
        self.objs.append((2,3,*p,*p,d/2,NUM[n]))
        self.vias.append((*p,n,d,h))
    def poly(self,f,n,points):
        self.planes.append((f,n,points))
    def add(self,n,f,w,points,kind):
        for a,b in zip(points,points[1:]):
            if dist(a,b)<.0001:continue
            a,b=xy(a),xy(b)
            self.tracks.append([f,n,w,a,b,kind])
            self.objs.append((1,1 if f=='F' else 2,*a,*b,w/2,NUM[n]))
    def tr(self,w,*points,f='B',kind='foto'):
        pins=[p for p in points if isinstance(p,str)]
        assert len(pins)>1
        for p in pins[1:]:self.join(pins[0],p)
        n=PADS[pins[0]]['net']
        assert all(layer(p)&(1 if f=='F' else 2) for p in pins)
        self.add(n,f,w,points,kind)
    def infer(self,w,*points,f='B'):self.tr(w,*points,f=f,kind='manual')
    def auto(self,p,q,n,w):
        buf=(D*4096)()
        l=len(self.objs)
        data=(D*(8*l))(*(num for rec in self.objs for num in rec))
        k=lib.route(data,l,NUM[n],int(n not in PRIMARY),*xy(p),layer(p),*xy(q),layer(q),w,buf,1350,230000)
        if k<2:return False
        points=[(round(x,3),round(y,3),'F' if lay==1 else 'B') for x,y,lay in
                (buf[3*i:3*i+3] for i in range(k-1,-1,-1))]
        for a,b in zip(points,points[1:]):
            if a[2]!=b[2]:
                assert a[:2]==b[:2]
                self.via(n,a[:2])
            else:self.add(n,a[2],w,[a[:2],b[:2]],'busca')
        self.join(p,q)
        return True
    def finish(self):
        wide={'P_RET','SEC','V22_BR','BUS','HOT','V22','G22','P_IN','V22_F','V54','G54','P_OUT','P_LC',
              'V22_JF','RET_JF','DRENO','L_IN','SW','SHUNT','RET_SW','CS_PRI'}
        pairs=[]
        for n,points in NETS.items():
            for p,q in combinations(points,2):
                if self.root(p)==self.root(q):continue
                # Valoriza trechos curtos e as pistas diferenciais.
                cost=dist(p,q)+(0 if layer(p)&layer(q) else 3.2)
                if n in ('RES','FB_H'):cost-=26
                if n in ('RES','SLOPE','MODE','SNS_F','OPTO_FB','G_CTRL'):cost-=15
                if p.startswith(('XSM10.1','XSM3.2','C21.2')) or q.startswith(('XSM10.1','XSM3.2','C21.2')):cost-=14
                if n=='P_OUT' and (p=='XSM10.1' or q=='XSM10.1') and (p=='PC38.2' or q=='PC38.2'):cost-=15
                pairs.append((cost,n,p,q))
        failed=[]
        for _,n,p,q in sorted(pairs):
            if self.root(p)==self.root(q):continue
            small=min(min(PADS[k]['w'],PADS[k]['h']) for k in [p,q])
            widths=[.91,.67,.47,.33,.24,.2] if n in wide else [.38,.28,.22,.2]
            if small<.6: widths=[.23,.2]
            elif small<.8:widths=[.36,.28,.21,.2]
            if any(self.auto(p,q,n,w) for w in widths):continue
            failed.append((n,p,q))
        for n,src in NETS.items():
            roots={self.root(p) for p in src}
            if len(roots)>1:self.failed.append((n,[sorted(p for p in src if self.root(p)==a) for a in sorted(roots)]))
    def save(self):
        tracks=self.tracks
        obj={'tracks':tracks,'vias':self.vias,'planes':self.planes}
        (DADOS/'roteamento.json').write_text('{\n'+',\n'.join(
            q+':[\n'+',\n'.join(json.dumps(r,ensure_ascii=False) for r in v)+'\n]' for q,v in (('"'+k+'"',lst) for k,lst in obj.items()))+'\n}\n')
        lengths=Counter()
        for f,n,w,a,b,k in tracks:lengths[k]+=dist(a,b)
        tab(DADOS/'trechos.csv','face rede largura x1 y1 x2 y2 base',
            ((f,n,w,*a,*b,k) for f,n,w,a,b,k in tracks))
        print(len(tracks),'segmentos',len(self.vias),'vias',len(self.planes),'regiões',Counter(t[-1] for t in tracks),
              {k:round(v,1) for k,v in lengths.items()})
        if self.failed:print('Em aberto',self.failed)

def rede(m):
    t=m.tr
    t(1.5,'J1.1',(70.76,38.95),(68.25,36.44),'XF1.1')
    t(1.5,'XF1.2',(75.66,32.95),'MOV1.1',(81.36,28.79),(86.91,28.79),(92.08,33.96),(92.08,58.82),'R73.1')
    t(1.5,'R73.1',(83.01,67.89),'C23.1','XL1.1')
    t(.44,'R73.2',(84.0,60.69),'R72.1')
    t(1.5,'MOV1.2',(85.05,37.88),(79.14,43.79),(75.96,43.79),'J1.2')
    t(1.5,'J1.2',(76.19,50.14),(79.49,50.14),'C23.2',(82,54.48),'XL1.2')
    t(1.45,'C23.2','R72.2')
    t(1.45,'XC5.2',(65.77,43.28),(65.77,50.9),(63.51,53.16),'XL1.4',(63.51,56.76),(61.66,58.61),'XBR1.2')
    t(1.45,'XBR1.3',(60.83,63.69),(63.51,66.37),'XL1.3')
    m.infer(1.43,'XC5.1',(58.91,49.46),(58.91,60.53),(55.75,63.69),'XBR1.3',f='F')
    t(.41,'XBR1.2',(52.36,58.61),(44.42,66.55),'D1.1')
    t(.41,'XBR1.3',(48.42,69.9),'D2.1')
    t(.67,'D1.2','D2.2')
    t(.67,'D2.2',(29.51,68.85),'R4.1')

def primario(m):
    t=m.tr
    t(1.76,'XBR1.1',(52.09,53.53),(48.76,56.86),(46.37,59.25),'XC2.1')
    t(1.92,'XBR1.1',(54.55,48.96),(52.13,46.54),'XC1.1')
    t(1.72,'XC1.1',(42.69,46.54),(40.43,48.8),'C35.1','C36.1','C31.1')
    t(1.47,'C31.1',(32.04,48.8),(30.65,47.41),'R38.1','R37.1','C2.1')
    t(1.66,'R37.1',(27.24,46.92),'T1.5')
    t(1.66,'D10.2',(22.17,42.06),(23.98,42.06),'C2.2','R37.2','R38.2')
    t(1.58,'T1.3','D10.1')
    t(.71,'T1.2','D9.1')
    t(1.87,'XC1.2',(46.1,33.08),'C17.1')
    t(1.72,'C35.2','C36.2','C31.2')
    t(1.67,'C35.2',(38.45,54.48),'T1.C',(37.04,57.36),'XC2.2')
    t(1.66,'R20.2','R21.2',(34.01,58.92),'T1.C')
    t(1.32,'R20.1','R21.1')
    t(.31,'R23.1',(5.84,46.42),(7.01,44.93),(7.68,44.93),(9.02,43.78),'U8.3')
    m.infer(1.5,'T1.3','XQ1.2')
    m.infer(1.52,'XQ1.3','R20.1')
    m.infer(.78,'D9.2','R1.1')
    m.infer(1.6,'XBR1.4',(48.45,68.77),'XC2.2',f='F')
    m.infer(1.48,'XC2.2',(41.32,61.64),(41.32,43.7),'XC1.2',f='F')
    m.infer(1.41,'XC2.2',(38.33,67.59),(18.98,67.59),'XC6.2',f='F')
    m.infer(1.23,'XC6.2',(15.6,67.09),(13.24,64.73),'T1.1',f='F')
    m.via('G_PRI',(16.67,61.28))
    m.add('G_PRI','B',.29,['XSM1.2',(14.53,59.14),(16.67,61.28)],'manual')
    m.add('G_PRI','F',.32,[(16.67,61.28),(17.36,60.59),'XQ1.1'],'manual')
    m.join('XSM1.2','XQ1.1')
    m.via('CS_PRI',(14.68,58.02))
    m.add('CS_PRI','B',.26,['XSM2.1',(14.68,58.02)],'manual')
    m.add('CS_PRI','F',.26,[(14.68,58.02),(14.68,60.66),(16.22,62.20),(19.95,62.20),(22.44,59.71),'XQ1.3'],'manual')
    m.join('XSM2.1','XQ1.3')
    # Foto 8. Os dois traços longos paralelos são distintos.
    t(.29,'U4.1',(6.17,54.61),'R23.2')
    t(.29,'U4.2',(7.17,54.56),'R22.1')
    t(.29,'U4.3',(8.17,54.55),'C21.2')
    t(.32,'U4.5',(10.17,55.20),(8.29,53.32),'C21.1')
    t(.32,'U4.6',(10.17,62.36),'R34.1')
    t(.29,'R58.2','R59.1')
    t(.38,'C38.1',(13.65,60.4037),(17.79,64.55),'XC6.1')
    t(.38,'C38.2',(13.65,62.0963),(16.7,65.15),(16.7,65.69),'XC6.2')
    m.infer(.34,'R1.2',(7.95,51.50),(11.23,54.78),(12.51,54.78),(18.48,60.75),'XC6.1')

    m.poly('B','CLAMP',[(19.35,44),(19.35,42),(20.6,40.7),(31.5,40.7),(31.5,44.2),(21.9,44.2)])
    m.poly('B','BUS',[(24.35,45.4),(52,45.4),(55.66,48.4),(55.66,54.42),(52.7,54.42),(46.38,60.74),(42.98,57.46),(42.98,50.06),(30.19,50.06),(27.24,53),(24.35,50.11)])
    m.poly('B','HOT',[(28.87,55.28),(32.83,51.32),(39.33,51.32),(39.33,58.36),(44.18,63.1),(42.8,64.4),(38.17,59.77),(28.87,59.77)])

def secundario(m):
    t=m.tr
    t(1.78,'T1.B',(29.85,21.7),(27.25,24.3),'D6.3')
    t(1.88,'T1.B',(32.32,22.46),'D11.2')
    t(1.22,'D6.1','D6.2',(29.54,30.03),(32.32,30.03),'D11.1')
    t(1.45,'D11.1',(33.43,29.43),(39.36,23.50),'C17.2')
    # Fotos 07, 08 e 22. Cada faixa lateral de U9 termina numa ilha
    # adjacente. Não completar o destino das vias sem apoio nas imagens.
    for i,r in enumerate(('R63','XSM4','XSM5','R66',None,'XSM7','XSM6','R61'),1):
        if r:t(.32,'U9.'+str(i),r+('.2' if i<5 else '.1'))
    m.infer(.43,'R63.1','XSM4.1')
    m.infer(.46,'U9.5',(20.14,27.48),(20.80,26.8232),'C33.2','C25.1')
    # O corredor escuro passa à direita dos dois cerâmicos, entre eles e D6.
    t(.91,'T1.A',(18.25,24.9725),'D13.2')
    m.infer(.57,'D13.2',(20.5832,25.14),'C33.1',(22.4974,26.0168),'C25.2')
    m.infer(.83,'D13.1',(12.42,25.14),(10.96,26.6),'U7.3')
    m.infer(.43,'D13.1',(15.7825,26.7),(16.5225,27.44),(19.505,27.44),'U9.5')
    m.infer(.51,'C25.1',(23.70,27.3058),(26.26,29.8658),'D6.1')
    # Leitura visual da malha óptica. A linha dos 22 V entra por
    # hipótese. As duas diagonais saindo de R42 e R47 aparecem na foto 08.
    t(.28,'R42.2',(6.19,29.64),(7.3428,30.7928),'R46.2','R39.1')
    t(.28,'R47.2',(7.26,29.35),(8.65,30.74),'XSM12.1')
    t(.26,'R41.2','R42.1')
    m.infer(.28,'R42.1','R47.1',(7.26,27.78),(7.50,27.54),(10.48,27.54),(10.73,27.79),'U7.1')
    m.infer(.34,'R41.1',(6.19,25.48),(6.78,24.89),(8.07,24.89),'U7.3')
    m.infer(.28,'U8.1','R46.1')
    m.infer(.28,'U8.2',(9.9728,32.6072),'R39.2','XSM12.2',(9.9728,30.48),(8.83,29.3372),'U7.2')
    t(1.32,'PC59.1','PC60.1','PC61.1')
    t(1.32,'PC59.2','PC60.2','PC61.2')
    t(1.25,'PR22.1','PR78.1')
    t(1.28,'PR22.2','PR78.2')
    t(.87,'J3.1','J3.2')
    t(.87,'J3.3','J3.4')
    t(.84,'XJ2.1','XJ2.2')
    t(.84,'XJ2.3','XJ2.4')
    t(.88,'XJ2.1','PC6.2')
    t(1.23,'XJ2.4',(85.95,18.84),'PC6.1')
    t(1.24,'PC8.1','PC9.1')
    t(1.54,'PC8.2','PC9.2')
    t(.29,'PR82.2',(47.73,5.30),(48.43,6.0),(49.11,6.0),'PU1.8')
    t(.27,'XSM9.2',(47.73,6.42),(48.13,6.82),'PU1.7')
    m.infer(1.46,'PC8.1',(69.55,13.25),'PL10.1')
    m.infer(1.43,'PL10.2',(72.64,19.06),'PC7.1','PL1.1')
    m.infer(1.26,'PC7.2','PL1.2')
    m.infer(1.18,'PL1.3',(80.47,18.8457),'PC6.1')
    m.infer(.95,'PL1.4',(80.22,16.0943),'PC6.2')
    m.infer(1.42,'T1.A',(18.25,16.92),(21.26,13.91),(22.46,12.71),'L7.1')
    m.infer(1.29,'XL2.1',(43.65,14.39),'PQ9.2',f='F')
    m.infer(1.54,'XL2.2',(60.4,14.39),'PQ16.1',f='F')
    m.infer(1.56,'PQ16.1',(61.37,13.03),'PQ17.7',f='F')
    for r in ['PQ9','PQ16','PQ17']:
        m.infer(1.07,r+'.1',r+'.2',r+'.3',f='F')
        m.infer(1.5,r+'.5',r+'.6',r+'.7',r+'.8',f='F')
    m.infer(1.54,'PQ16.8',(69.57,15.005),(71.42,13.15),'PC64.1',f='F')
    m.infer(1.16,'PC58.1',(45.73,8.6),(47.847,6.483),'PC23.1',f='F')
    # Par longo sob os circuitos da saída, com vias de transição no filtro.
    m.infer(.54,'J3.3',(77.38,7.49),(70.69,.80),(13.53,.80),(11.55,2.78),'C41.2','C42.2')
    m.infer(.43,'C42.1','C41.1')
    m.via('V22',(9.05,3.61))
    m.add('V22','B',.43,['C42.1',(9.05,3.61)],'manual')
    m.add('V22','F',.53,[(9.05,3.61),(11.84,.82),(72.37,.82),'J3.1'],'manual')
    m.join('C42.1','J3.1')
    m.infer(.25,'PU1.16',(58.44,7.905),'PD14.2')
    m.via('LO',(60.57,7.66))
    m.add('LO','B',.25,[(58.44,7.905),(60.325,7.905),(60.57,7.66)],'manual')
    m.add('LO','F',.28,[(60.57,7.66),'PQ17.4'],'manual')
    m.join('PD14.2','PQ17.4')
    m.poly('B','RET_SW',[(24.51,16.85),(43.04,16.85),(43.04,20.94),(37.44,20.94),(37.44,24.3),(35.4,26.34),(24.51,26.34)])
    m.poly('B','SEC',[(22.1,27.3),(34.72,27.3),(38.64,23.38),(38.64,21.48),(43,21.48),(43,24.12),(34.15,32.97),(22.1,32.97)])
    m.poly('B','SHUNT',[(35,12.72),(43.13,12.72),(43.13,16.25),(35,16.25)])
    m.poly('B','P_IN',[(35,6.51),(44.83,6.51),(44.83,12.34),(35,12.34)])
    m.poly('B','V54',[(83.95,10.91),(86.9,10.91),(86.9,21.27),(79.2,21.27),(79.2,17.32),(83.95,17.32)])

def planos(m):
    # Limites aproximados por contraste da máscara e caminhos de corrente.
    # A associação de uma área a uma rede continua sendo uma hipótese.
    m.poly('B','V22_BR',[(16.9,14.15),(19.8,14.15),(21.6,11.1),(21.6,7.1),(31.5,7.1),(31.5,16.4),(24.1,16.4),(24.1,25.98),(17,25.98)])
    m.poly('B','SEC',[(2.1,15.1),(14.95,15.1),(16.4,16.4),(16.4,26.46),(23.45,26.46),(23.45,32.82),(2.1,32.82)])
    m.poly('B','P_RET',[(43.52,2.15),(68.75,2.15),(71.95,5.35),(71.95,10.15),(64.28,10.15),(64.28,19.84),(76.54,19.84),(76.54,24.42),(43.52,24.42)])
    m.poly('B','P_OUT',[(64.9,10.94),(70.49,10.94),(71.46,11.91),(71.46,16.35),(64.9,16.35)])
    m.poly('B','P_LC',[(66.95,18.04),(73.2,18.04),(73.2,17.04),(77.5,17.04),(77.5,20.79),(66.95,20.79)])
    m.poly('B','G54',[(79,10.68),(83.55,10.68),(83.55,16.8),(78.9,16.8)])
    m.poly('B','HOT',[(2,42.12),(12.3,42.12),(14.2,44.02),(14.2,54.15),(17,56.95),(17,68.55),(11.24,68.55),(1.87,64.14)])
    m.poly('B','HOT',[(44.27,30.37),(47.52,33.62),(47.52,40.4),(44.8,40.4),(42.45,33.54)])
    m.poly('F','V22_BR',[(18,3.3),(35.06,3.3),(35.06,10.54),(26.56,10.54),(26.56,17.16),(21.43,22.29),(16,22.29),(16,13.51),(18,11.51)])
    m.poly('F','SEC',[(4.3,10.97),(15.4,10.97),(15.4,23.1),(29.3,23.1),(34.64,28.44),(34.64,32.89),(4.3,32.89)])
    m.poly('F','HOT',[(1.47,42.18),(12.85,42.18),(14.52,43.85),(14.52,60.20),(19.32,65),(40.15,65),(40.15,38.23),(48.5,38.23),(48.5,61.9),(55.97,69.37),(55.97,72.48),(11.24,72.48),(11.24,67),(1.47,64.7)])
    m.poly('F','SHUNT',[(35.45,11.25),(39.15,11.25),(39.15,17.22),(35.45,17.22)])
    m.poly('F','P_IN',[(36.1,6.76),(48.95,6.76),(48.95,9.84),(36.1,9.84)])
    m.poly('F','L_IN',[(42.45,12.14),(49.1,12.14),(49.1,17.6),(42.45,17.6)])
    m.poly('F','SW',[(54.8,11.5),(64.98,11.5),(64.98,13.96),(61.69,13.96),(61.69,18.43),(54.8,18.43)])
    m.poly('F','P_RET',[(58.54,3),(75.07,3),(75.07,7.94),(66.8,7.94),(66.8,9.62),(60.47,9.62),(58.54,7.67)])
    m.poly('F','P_OUT',[(65.6,10.66),(73.62,10.66),(73.62,21.99),(65.6,21.99)])
    m.poly('F','P_RET',[(74.43,10.46),(87.52,10.46),(93.74,16.68),(93.74,24.62),(74.43,24.62)])
    # Fileiras de vias equivalentes para regiões com furos visíveis nas fotos 3, 5, 8 e 9.
    # Os centros exatos e a metalização das vias reais não foram medidos.
    for n,x,y,nx,ny in [('SEC',25.43,31.45,6,2),('SHUNT',36.07,13.35,2,4),
                        ('P_OUT',67.18,13.38,2,2),('P_RET',62.1,5.5,5,2)]:
        for i in range(nx):
            for j in range(ny):
                a,b=round(x+.8*i,3),round(y+.8*j,3)
                for typ,face,x1,y1,x2,y2,rad,net in m.objs:
                    if typ==1 and net==NUM[n]:continue
                    if typ==0: d=math.hypot(max(x1-a,a-x2,0),max(y1-b,b-y2,0))
                    else:
                        u,v=x2-x1,y2-y1
                        s=max(0,min(1,((a-x1)*u+(b-y1)*v)/(u*u+v*v+1e-12)))
                        d=math.hypot(a-x1-s*u,b-y1-s*v)-rad
                    if d<.55:break
                else:m.via(n,(a,b),.61,.30)

if __name__=='__main__':
    import sys
    model=Model()
    for fn in (rede,primario,secundario):fn(model)
    if '--manual' not in sys.argv: model.finish()
    planos(model)
    model.save()
