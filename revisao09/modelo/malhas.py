"""Biblioteca geométrica do estudo em mm. Vértices, normais e faces originais.
Unidades locais dos componentes: x para a direita, y para cima e z para fora.
"""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from math import sin,cos,pi,hypot
import numpy as np
import trimesh as tm
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
from shapely.geometry import Point,Polygon,box as rectangle
from shapely import unary_union
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from placa import *

# cor sRGB, metalicidade, rugosidade
MAT={
    'laminado':('416447',.12,.68),'mascara':('0c4c38',.17,.48),'ilha':('287452',.29,.41),
    'trilha':('226948',.35,.38),'seda':('eef4e2',0,.58),'ouro':('d99a44',.82,.34),
    'aluminio':('cdd1d4',.81,.34),'aco':('939ca4',.85,.28),'estanho':('d1c9b9',.86,.25),
    'solda':('c0c1bd',.91,.29),'cobre':('cb6027',.69,.3),'cobre2':('ee8035',.74,.25),
    'ferrite':('33363a',.20,.53),'grafite':('202329',.02,.59),'preto':('0e1218',.06,.44),
    'borracha':('13171c',.02,.77),'cinza':('b9bcb9',.04,.44),'plastico':('ede9dd',.01,.38),
    'papel':('ecebdd',.02,.8),'azul':('1063b1',.24,.29),'tampa':('dfe6e7',.6,.45),
    'tinta':('193250',.05,.45),'laser':('77766b',.04,.68),'fita':('f7da43',.03,.39),
    'fita2':('ffe669',.08,.33),'ocre':('d49619',.12,.22),'ceramica':('b99169',.02,.53),
    'epoxi':('1467a5',.02,.23),'resina':('216888',.07,.16),'cola':('e8dcb2',0,.42),
    'enrolamento':('eee9de',.01,.35),'bobina':('565962',.19,.62),'121':('a9a89e',.23,.60),
    'fio_amarelo':('df9929',.33,.22),'fio_branco':('f1f1eb',0,.32),'fio_preto':('181d25',0,.33),
    'fio_verde':('146562',.02,.35),'fio_vermelho':('b4393c',.04,.32),'malha':('1d2128',.04,.70),
    'N1':('d77931',.65,.31),'N2':('35c4cf',.38,.29),'N3':('eb9d43',.66,.30),
    'N4':('c779bd',.54,.3),'folha':('d79a40',.62,.26),'isolante':('fcde95',.04,.5),
}
MODELO=BASE/'3d'
TEMP=ROOT/'.local'/'r09'
for folder in [MODELO,TEMP]:folder.mkdir(parents=True,exist_ok=True)
def matrix(ang):
    return Rotation.from_euler('xyz',ang,degrees=True).as_matrix() if ang is not None else np.eye(3)
def unit(v):
    return v/np.maximum(1e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def join(parts):
    a,b,c=zip(*parts)
    shift=np.cumsum([0]+[len(q) for q in a[:-1]])
    return np.vstack(a).astype('f4'),np.vstack([j+i for i,j in zip(shift,b)]).astype('u4'),np.vstack(c).astype('f4')

def normals(v,f):
    tris=v[f]
    fn=unit(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]))
    n=np.zeros_like(v,dtype=float)
    for i in range(3):np.add.at(n,f[:,i],fn)
    return unit(n)

@lru_cache(None)
def walls(rows,n):
    a=np.arange((rows-1)*n,dtype=int)
    b=np.where((a+1)%n,a+1,a+1-n)
    return np.vstack((np.column_stack([a,b,b+n]),np.column_stack([a,b+n,a+n])))
def loft(circles,fill=True):
    circles=np.asarray(circles,dtype=float)
    m,n,_=circles.shape
    v=circles.reshape(-1,3); faces=walls(m,n)
    parts=[(v,faces,normals(v,faces))]
    if fill:
        for cap,side in [(circles[0],-1),(circles[-1],1)]:
            a=np.arange(1,n-1)
            f=np.column_stack([np.zeros(n-2,dtype=int),a,a+1])
            if side<0:f=f[:,::-1]
            nm=unit(np.cross(cap[n//3]-cap[0],cap[2*n//3]-cap[0]))*side
            parts.append((cap,f,np.tile(nm,(n,1))))
    return join(parts)

def toradial(profile,segments=40,fill=True):
    angle=np.arange(segments)*2*pi/segments
    return loft([np.column_stack([r*np.cos(angle),r*np.sin(angle),np.full(segments,z)]) for r,z in profile],fill)
@lru_cache(256)
def roundbox(w,h,d,r=.25,bevel=.075,n=4):
    r=min(w*.499,h*.499,max(.004,r))
    b=min(r*.996,d*.498,bevel)
    xy=np.repeat(np.array([[1,1],[-1,1],[-1,-1],[1,-1]],float),n,axis=0)*[w*.5-r,h*.5-r]
    a=np.concatenate([np.linspace(i*pi/2,(i+1)*pi/2,n) for i in range(4)])
    cs=np.column_stack([np.cos(a),np.sin(a)])
    v=[]
    for z,k in ([(0,b),(.28*b,.26*b),(b,0),(d-b,0),(d-.28*b,.26*b),(d,b)] if b>.001 else [(0,0),(d,0)]):
        v.append(np.column_stack([xy+cs*(r-k),np.full(n*4,z)]))
    return loft(v)
def spline(points,n=60):
    v=np.float64(points)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
    return CubicSpline(s,v,bc_type='natural')(np.linspace(0,s[-1],n))

def swept(points,r,segments=9):
    v=np.float64(points)
    tang=unit(np.gradient(v,axis=0))
    start=np.eye(3)[np.argmin(abs(tang[0]))]
    nor=np.empty_like(v)
    nor[0]=unit(np.cross(tang[0],start))
    for i in range(1,len(v)):
        p=nor[i-1]-np.dot(nor[i-1],tang[i])*tang[i]
        nor[i]=p/max(np.linalg.norm(p),1e-12)
    bitan=np.cross(tang,nor)
    t=np.arange(segments)*(2*pi/segments)
    n=nor[:,None,:]*np.cos(t)[None,:,None]+bitan[:,None,:]*np.sin(t)[None,:,None]
    rad=np.broadcast_to(np.asarray(r),(len(v),))
    shell=v[:,None,:]+n*rad[:,None,None]
    return loft(shell)
def geometry(poly,z=0,d=0):
    parts=[]
    for piece in getattr(poly,'geoms',[poly]):
        if not isinstance(piece,Polygon) or piece.is_empty or piece.area<1e-7: continue
        if d>0:
            m=tm.creation.extrude_polygon(piece,d,engine='earcut')
            tri=m.triangles
            pts=tri.reshape(-1,3)+[0,0,z]
            parts.append((pts,np.arange(len(pts)).reshape(-1,3),np.repeat(m.face_normals,3,axis=0)))
        else:
            xy,f=tm.creation.triangulate_polygon(piece,engine='earcut')
            pts=np.column_stack([xy,np.full(len(xy),z)])
            parts.append((pts,f,np.tile([0.,0.,1.],(len(pts),1))))
    return join(parts) if parts else None

class CurvePen(BasePen):
    def __init__(self,gs):
        super().__init__(gs)
        self.path=[]
        self.out=[]
    def _moveTo(self,p):self.path=[p]
    def _lineTo(self,p):self.path.append(p)
    def _qCurveToOne(self,u,v):
        t=np.linspace(0,1,6)[1:,None]
        self.path.extend((1-t)**2*self.path[-1]+2*(1-t)*t*u+t*t*v)
    def _curveToOne(self,u,v,w):
        t=np.linspace(0,1,7)[1:,None]
        self.path.extend((1-t)**3*self.path[-1]+3*(1-t)**2*t*u+3*(1-t)*t*t*v+t**3*w)
    def _closePath(self):
        if len(self.path)>2:self.out.append(Polygon(self.path).buffer(0))
        self.path=[]
    _endPath=_closePath

@lru_cache(5)
def family(name):
    face=TTFont('/usr/share/fonts/truetype/liberation/Liberation'+name+'.ttf')
    return face.getBestCmap(),face.getGlyphSet()

@lru_cache(300)
def letter(ch,name):
    cmap,gs=family(name)
    glyph=gs[cmap.get(ord(ch),'space')]
    pen=CurvePen(gs)
    glyph.draw(pen)
    shape=Polygon()
    for g in pen.out:shape=shape.symmetric_difference(g)
    return geometry(shape),glyph.width

class Book:
    def __init__(self): self.layers=defaultdict(list);self.ref='PCI';self.group=''
    def obj(self,r,group=''):
        self.ref=r
        self.group=group
        self.shift=np.zeros(3)
        self.rot=np.eye(3)
        return self
    def place(self,p,ang=None):
        self.rot=matrix(ang)
        self.shift=np.array(p,dtype=float)
    def put(self,geo,mat,xyz=(0,0,0),rot=None):
        if geo is None:return
        assert mat in MAT,mat
        v,f,n=geo
        m=matrix(rot)
        self.layers[self.ref,self.group,mat].append(((v@m.T+xyz)@self.rot.T+self.shift,f,(n@m.T)@self.rot.T))
    def box(self,w,h,z,mat,x=0,y=0,b=0,r=.15,ang=None,bevel=.08,n=4):
        self.put(roundbox(w,h,z,r,bevel,n),mat,(x,y,b),ang)
    def cyl(self,r,h,mat,x=0,y=0,b=0,ang=None,n=48,bevel=.08):
        t=min(bevel,r*.48,h*.48)
        p=[(r-t,0),(r,t),(r,h-t),(r-t,h)] if t>0 else [(r,0),(r,h)]
        self.put(toradial(p,n),mat,(x,y,b),ang)
    def turn(self,r,mat,x=0,y=0,b=0,ang=None,n=48,fill=True):
        self.put(toradial(r,n,fill),mat,(x,y,b),ang)
    def tube(self,pts,r,mat,smooth=None,sides=9):
        if smooth:pts=spline(pts,smooth)
        self.put(swept(pts,r,sides),mat)
    def label(self,s,x,y,z,w,h,mat='seda',ang=None,font='Sans-Bold',wrap=0,tracking=55):
        parts=[]
        cur=0
        for ch in s:
            g,adv=letter(ch,font)
            if g:
                v,f,n=g
                parts.append((v+[cur,0,0],f,n))
            cur+=adv+tracking
        if not parts:return
        v,f,n=join(parts)
        v-=(v.max(axis=0)+v.min(axis=0))*.5
        v[:,:2]*=np.minimum([w,h]/np.ptp(v[:,:2],axis=0),h/1350*1.6)
        if wrap:
            a=v[:,0]/wrap
            cs,ss=np.cos(a),np.sin(a)
            v[:,0]=ss*wrap;v[:,2]=cs*wrap
            n[:,0]=ss;n[:,2]=cs
        self.put((v,f,n),mat,(x,y,z),ang)
    def parts(self):
        for k,l in self.layers.items():yield k,join(l)
    @staticmethod
    def transform(ref):
        if ref not in PECAS:return np.eye(3),np.zeros(3)
        c=PECAS[ref]
        front=c['face']=='F'
        return np.diag([1,1,1] if front else [1,-1,-1]),np.array([c['x']-50,37.5-c['y'],0 if front else -1.6])
    def global_parts(self):
        for key,(v,f,n) in self.parts():
            rot,s=self.transform(key[0])
            yield key,((v@rot.T+s).astype('f4'),f,(n@rot.T).astype('f4'))
