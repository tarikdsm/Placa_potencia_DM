"""Gera a cena Blender editável. Execute com blender -b -t 12 -P estudio.py."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector,Matrix

BASE=Path(__file__).resolve().parents[1]
DEST=BASE/'3d'
dados=json.loads((BASE/'dados/montagem.json').read_text())
pecas=dados['parts']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='UDR  •  montagem e separação'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
scene.unit_settings.scale_length=1
bpy.ops.import_scene.gltf(filepath=str(DEST/'UDR_09.glb'),import_shading='NORMALS',merge_vertices=False)
bpy.ops.object.select_all(action='DESELECT')
def mm(pt):return Vector(pt)*.001
def group(name):
    c=bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c
def move(obj,c):
    for coll in obj.users_collection:coll.objects.unlink(obj)
    c.objects.link(obj)
c0=group('00  •  Laminado, cobre e solda')
cs={name:group('0'+name[0]+'  •  '+name[2:]) for name in sorted(set(d['stage'] for d in pecas.values()))}
c6=group('06  •  Câmeras e iluminação')
for ob in list(scene.objects):
    if ob.name in pecas or ob.name in ('Terminais','PCI','Fixacao'):
        ref=ob.name
        d=pecas.get(ref)
        coll=c0 if d is None else cs[d['stage']]
        move(ob,coll)
        for child in list(ob.children):move(child,coll)
        ob.empty_display_type='PLAIN_AXES'
        ob.empty_display_size=.0014
        if d:
            # Pivô está no centro local da peça. Os filhos conservam os vértices globais do GLB.
            center=mm((d['x']-50,37.5-d['y'],0 if d['face']=='F' else -1.6))
            for child in ob.children:
                child.location-=center
            ob.location=center
            ob['Inscrição ou hipótese']=d['val']
            ob['Face']=d['face']
            ob['Fotografias']=', '.join(d['photos'])
            ob['Observação']=d['note']
            ob['Conexões']=', '.join(p['num']+p['grade']+p['net'] for p in d['pads'])
            delta=Vector((center.x*.23,center.y*.29,(.018+d['z']*.00049) if d['face']=='F' else -.017))
        else:
            center=Vector((0,0,0))
            delta=Vector((0,0,.007 if ref=='Fixacao' else 0))
        if delta.length>.00001:
            for frame,k in ((1,0),(34,0),(112,1),(150,1),(224,0),(240,0)):
                ob.location=center+delta*k
                ob.keyframe_insert('location',frame=frame)
            ob.location=center
for ob in list(scene.objects):
    if ob.type!='MESH':continue
    ref,part,mat=ob.name.split('__')
    if ref=='T1' and part:
        ob['Parte']=part
        start=ob.location.copy()
        delta={'faixa':43,'ferrite_superior':31,'isolamento':20,'folha':12,'N4':6,'N3':3,
               'N1':0,'N2':1.5,'ferrite_inferior':-9,'base':-14}
        if part in delta:
            for frame,k in ((1,0),(61,0),(118,1),(146,1),(197,0),(240,0)):
                ob.location=start+mm((0,0,delta[part]*k))
                ob.keyframe_insert('location',frame=frame)
            ob.location=start
for coll in list(scene.collection.children):
    if coll!=c6 and not len(coll.objects):bpy.data.collections.remove(coll)
scene.render.engine='CYCLES'
scene.cycles.samples=30
scene.cycles.max_bounces=6
scene.cycles.use_denoising=True
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.047
scene.cycles.diffuse_bounces=3
scene.cycles.glossy_bounces=3
scene.render.resolution_x=2400
scene.render.resolution_y=1500
scene.render.resolution_percentage=100
scene.render.fps=24
scene.view_settings.exposure=-.62
scene.frame_start=1;scene.frame_end=240
scene.timeline_markers.new('Montagem',frame=1)
scene.timeline_markers.new('Vista explodida',frame=125)
scene.timeline_markers.new('Montagem final',frame=230)
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.render.film_transparent=False
world=bpy.data.worlds.new('Fundo petróleo')
if bpy.app.version<(5,0,0):world.use_nodes=True
scene.world=world
nodes=world.node_tree.nodes
nodes.get('Background').inputs[0].default_value=(.41,.49,.63,1)
nodes.get('Background').inputs[1].default_value=.48
fundo=nodes.new('ShaderNodeBackground')
fundo.inputs[0].default_value=(.011,.022,.038,1)
raio=nodes.new('ShaderNodeLightPath')
mix=nodes.new('ShaderNodeMixShader')
link=world.node_tree.links.new
link(raio.outputs['Is Camera Ray'],mix.inputs[0])
link(nodes.get('Background').outputs[0],mix.inputs[1])
link(fundo.outputs[0],mix.inputs[2])
link(mix.outputs[0],nodes.get('World Output').inputs[0])
def aim(o,p,t):
    o.location=mm(p)
    o.rotation_euler=(mm(t)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,p,wh,w,color,target=(0,0,5)):
    data=bpy.data.lights.new(name,'AREA')
    o=bpy.data.objects.new(name,data)
    c6.objects.link(o)
    data.energy=w
    data.shape='RECTANGLE'
    data.size=wh[0]*.001
    data.size_y=wh[1]*.001
    data.color=color
    aim(o,p,target)
    return o
light('Difusor',(42,-60,105),(98,124),.40,(1,.94,.82))
light('Céu',(-87,30,65),(114,46),.26,(.65,.81,1))
light('Recorte',(12,84,32),(134,19),.25,(.71,.98,1))
light('Lateral',(-96,-45,11),(12,87),.15,(1,.65,.45))
light('Retorno',(34,-38,-96),(104,87),.32,(.85,.93,1))
light('Borda',(-53,61,-47),(18,114),.23,(.75,1,.93))
def camera(name,p,t,lens=57,ortho=0):
    data=bpy.data.cameras.new(name)
    data.lens=lens
    data.clip_start=.0004
    data.clip_end=5.5
    data.display_size=.009
    ob=bpy.data.objects.new(name,data)
    c6.objects.link(ob)
    aim(ob,p,t)
    if ortho:
        data.type='ORTHO'
        data.ortho_scale=ortho*.001
    return ob
hero=camera('A • Conjunto',(-75,-150,181),(5,-3,5),47)
verso=camera('B • Trilhas',(-39,-85,-237),(5,-1,-1),44)
t1=camera('C • Transformador',(-69,-72,68),(-30,0,8),74)
planta=camera('D • Planta',(0,0,200),(0,0,0),ortho=126)
bck=camera('E • Soldas',(0,.001,-200),(0,0,0),ortho=126)
cut=camera('F • Conjunto aberto',(-156,-299,133),(2,1,23),53)
for frame,p,t in ((1,(-75,-150,181),(5,-3,5)),(34,(-80,-144,178),(5,-3,5)),
                  (110,(-141,-281,145),(-2,0,27)),(151,(-175,-269,160),(-1,2,25)),
                  (224,(58,-172,152),(5,0,6)),(240,(62,-167,154),(5,0,6))):
    aim(hero,p,t)
    hero.keyframe_insert('location',frame=frame)
    hero.keyframe_insert('rotation_euler',frame=frame)
scene.camera=hero
scene.frame_set(1)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.clip_start=.00045
            v.clip_end=6
            v.overlay.show_overlays=False
            v.region_3d.view_location=(0,0,.009)
            v.region_3d.view_distance=.208
            v.region_3d.view_rotation=hero.rotation_euler.to_quaternion()
            v.shading.type='SOLID'
            v.shading.color_type='MATERIAL'
            v.shading.light='STUDIO'
            v.shading.show_cavity=True
            v.shading.cavity_type='WORLD'
for m in bpy.data.materials:
    if m.node_tree and (node:=m.node_tree.nodes.get('Principled BSDF')):
        m.diffuse_color=node.inputs['Base Color'].default_value
scene.render.filepath='//quadros/udr-'
texto=bpy.data.texts.new('LEIA-ME')
texto.write('UDR R09  /  Reconstituição documental\n\nCena métrica. Linha do tempo de 10 segundos. Montagem no quadro 1, separação no 125.\nAs cores internas de T1 separam os enrolamentos. A seção do carretel e o caminho\ndos fios ilustram o arranjo físico. A geometria e o cobre não foram medidos.\nNa coleção de cada circuito, selecione a referência para consultar as propriedades\ncom as fotos e as redes propostas. + cobre aparente, ~ inferência, ? hipótese, - em aberto.\nO isolamento e a pinagem não foram certificados. Não fabricar ou energizar.\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(DEST/'UDR_09.blend'),compress=True)
def render(cam,name,w,h,frame=1):
    scene.frame_set(frame)
    scene.camera=cam
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=str(DEST/(name+'.png'))
    bpy.ops.render.render(write_still=True)
if '--capa' in sys.argv:
    render(hero,'frente',2400,1500)
if '--previa' in sys.argv:
    scene.cycles.samples=6
    render(hero,'frente',1280,800)
    render(verso,'verso',1280,800)
elif '--imagens' in sys.argv:
    render(hero,'frente',2400,1500)
    render(verso,'verso',2400,1500)
    render(t1,'transformador',1760,1320)
    render(cut,'explodida',2400,1500,125)
