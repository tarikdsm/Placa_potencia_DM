"""Publica as malhas em GLB, VRML do KiCad e cache numérico para o filme."""
from componentes import construir
from malhas import *


def rgb(name):
    return np.array(list(bytes.fromhex(MAT[name][0])))/255.
def cor(name):
    c=rgb(name)
    return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def numerico(parts):
    data={}
    info=[]
    for i,((ref,division,material),(v,f,n)) in enumerate(parts):
        assert np.all(np.isfinite(v)) and np.all(np.isfinite(n)),(ref,material)
        data['v'+str(i)]=v
        data['f'+str(i)]=f
        data['n'+str(i)]=n
        info.append([ref,division,material])
    np.savez(TEMP/'malhas.npz',**data)
    (TEMP/'grupos.json').write_text(json.dumps(info))
def glb(parts):
    # glTF tem eixo vertical Y e usa metros.
    M=np.array([[1,0,0],[0,0,1],[0,-1,0]])
    sc=tm.Scene(base_frame='UDR')
    materias={a:tm.visual.material.PBRMaterial(name=a,baseColorFactor=[*cor(a),1.],
           metallicFactor=b,roughnessFactor=c,doubleSided=True) for a,(_,b,c) in MAT.items()}
    frames=set()
    for i,((ref,g,m),(v,f,n)) in enumerate(parts):
        if ref not in frames:
            sc.graph.update(frame_to=ref,frame_from='UDR',matrix=np.eye(4))
            frames.add(ref)
        name=ref+'__'+g+'__'+m
        mesh=tm.Trimesh(vertices=v@M.T*.001,faces=f,vertex_normals=n@M.T,process=False,validate=False)
        mesh.visual=tm.visual.TextureVisuals(material=materias[m])
        mesh.metadata.update(referencia=ref,grupo=g)
        sc.add_geometry(mesh,geom_name=name,node_name=name,parent_node_name=ref)
    target=MODELO/'UDR_09.glb'
    def corrigir(tree):
        # O fator de cor do glTF é linear. Evita a quantização em 8 bits nos tons escuros.
        for entry in tree['materials']:
            entry['pbrMetallicRoughness']['baseColorFactor']=[*cor(entry['name']),1.]
        tree['asset']['extras']={'unidade':'metro','estudo':'UDR R09 • reconstrução óptica e funcional'}
    target.write_bytes(tm.exchange.gltf.export_glb(sc,include_normals=True,tree_postprocessor=corrigir))
    reloaded=tm.load_scene(target,process=False)
    assert len(reloaded.geometry)==len(parts)
    print(f'{target.name} • {target.stat().st_size/1e6:.2f} MB • {len(frames)} grupos • {sum(len(f) for _,(_,f,_) in parts)} triângulos')
def vrml(book):
    dest=PCB/'volumes'
    dest.mkdir(exist_ok=True)
    groups=defaultdict(list)
    for (r,g,m),(v,f,n) in book.parts():
        if r not in PECAS or g=='chicote':continue
        # A versão para KiCad exibe a parte externa. Corte de T1 disponível no GLB.
        if g in ('N1','N2','N3','N4','folha'):continue
        v=v/2.54
        albedo=' '.join(f'{z:.3f}' for z in rgb(m))
        xyz=', '.join(f'{x:.5f} {y:.5f} {z:.5f}' for x,y,z in v)
        ind=', '.join(f'{i} {j} {k} -1' for i,j,k in f)
        groups[r].append('Shape { appearance Appearance { material Material { diffuseColor '+albedo+
                    ' specularColor 0.16 0.16 0.16 shininess 0.32 } } geometry IndexedFaceSet { solid FALSE creaseAngle 0.69 coord Coordinate { point [ '+
                    xyz+' ] } coordIndex [ '+ind+' ] } }')
    for name,shapes in groups.items():
        (dest/(name+'.wrl')).write_text('#VRML V2.0 utf8\n# UDR R09 - forma estimada em unidades de 0.1 polegada.\n'+'\n'.join(shapes)+'\n',encoding='ascii')
    assert set(groups)=={r for r,d in PECAS.items() if d['status'] in (1,3)}
    print(len(groups),'modelos de encapsulamento para KiCad')
def run():
    book=construir()
    parts=list(book.global_parts())
    numerico(parts)
    glb(parts)
    vrml(book)
if __name__=='__main__':run()
