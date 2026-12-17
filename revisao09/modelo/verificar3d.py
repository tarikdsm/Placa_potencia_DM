"""Confere a montagem digital. Não certifica afastamentos nem o protótipo."""
from itertools import combinations
import json, struct
from pathlib import Path
import numpy as np
from shapely.geometry import MultiPoint
from placa import *
d=ROOT/'.local'/'r09'
glb=(BASE/'3d'/'UDR_09.glb').read_bytes()
assert glb[:4]==b'glTF' and len(glb)==struct.unpack_from('<I',glb,8)[0]
g=json.loads(glb[20:20+struct.unpack_from('<I',glb,12)[0]])
def pos(i):
    acc=g['accessors'][i]
    view=g['bufferViews'][acc['bufferView']]
    off=28+struct.unpack_from('<I',glb,12)[0]+view.get('byteOffset',0)+acc.get('byteOffset',0)
    assert acc['type']=='VEC3' and acc['componentType']==5126
    v=np.frombuffer(glb,dtype='<f4',count=3*acc['count'],offset=off).reshape((-1,3))
    assert np.isfinite(v).all()
    return v[:,[0,2,1]]*[1000,-1000,1000]
groups=defaultdict(list)
tri=0
for o in g['nodes']:
    if 'mesh' not in o:continue
    r,tag,cor=o['name'].split('__')
    for prim in g['meshes'][o['mesh']]['primitives']:
        v=pos(prim['attributes']['POSITION'])
        tri+=g['accessors'][prim['indices']]['count']//3
        if tag not in ('chicote',*FIO.values()):groups[r].append(v)
        if tag in FIO.values():
            k=next(k for k,z in FIO.items() if z==tag)
            p=PADS['T1.'+k]
            end=v[v[:,2]<-.25]
            assert end.size and np.linalg.norm(end[:,:2].mean(axis=0)-[p['x']-50,37.5-p['y']])<.35,tag
refs={r for r,k in PECAS.items() if k['status'] in (1,3)}
assert set(groups)==refs|{'PCI','Terminais','Fixacao'}
assert {a.stem for a in (PCB/'volumes').glob('*.wrl')}==refs
assert {a.stem for a in (PCB/'UDR09.pretty').glob('*.kicad_mod')}==set(PECAS)
for face in 'FB':
    h={}
    for r,k in PECAS.items():
        if k['status']!=1 or k['face']!=face:continue
        v=np.vstack(groups[r])
        v=v[(v[:,2]>.32) if face=='F' else (v[:,2]<-1.92)]
        h[r]=MultiPoint(v[:,:2]).convex_hull
    conflitos=[(a,b) for a,b in combinations(h,2) if h[a].intersects(h[b])]
    assert not conflitos,conflitos
    print(face,len(h),'corpos • sem sobreposição das projeções acima de 0,32 mm, excluídos cola, resina e cabos')
print(len(g['meshes']),'malhas •',tri,'triângulos • 3 fios de T1 verificados até o furo da placa')
