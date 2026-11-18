"""R8 saloon variant: copy the 200 master, modifying only its rear geometry."""
import bpy
import os
import json
import math
import importlib.util
from mathutils import Vector

ROOT = os.path.dirname(__file__)
BASE = os.path.dirname(os.path.dirname(ROOT))
OUT = os.path.join(ROOT, 'citycars', '4.5')
REF = os.path.join(ROOT, 'citycars', 'references', 'rover-400-r8')
MASTER = os.path.join(OUT, 'rover-400-r8.blend')
DAE = os.path.join(OUT, 'rover-400-r8.dae')

def helpers():
    spec = importlib.util.spec_from_file_location('r400_helpers', os.path.join(ROOT,'rover_200_r8_mesh.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.MASTER, m.DAE, m.REF = MASTER, DAE, REF
    return m

def bounds(ob):
    vs=[ob.matrix_world @ Vector(v) for v in ob.bound_box]
    return [a for i in range(3) for a in (min(v[i] for v in vs), max(v[i] for v in vs))]

def build():
    h=helpers()
    lib=h.library()
    source=bpy.data.scenes.get('Rover200R8StageA')
    if source is None:
        with bpy.data.libraries.load(os.path.join(OUT,'rover-200-r8.blend'),link=False) as (a,b):
            b.scenes=['Rover200R8StageA']
        source=b.scenes[0]
    old=bpy.data.scenes.get('Rover400R8StageA')
    if old:
        for ob in list(old.objects):
            bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.scenes.remove(old)
    for mat in list(bpy.data.materials):
        if mat.name.startswith('Rover400R8') and mat.users==0:
            bpy.data.materials.remove(mat)
    scene=bpy.data.scenes.new('Rover400R8StageA')
    bpy.context.window.scene=scene
    h.enum(scene.unit_settings,'system','METRIC')
    scene.unit_settings.scale_length=1
    materials={}
    for src in source.objects:
        if src.type!='MESH' or not src.name.startswith('Rover200R8'):
            continue
        if src.name.endswith('_Spoiler'):
            continue
        ob=src.copy()
        ob.data=src.data.copy()
        ob.name=src.name.replace('Rover200R8','Rover400R8')
        ob.data.name=ob.name+'Mesh'
        scene.collection.objects.link(ob)
        for slot in ob.material_slots:
            mat=slot.material
            if mat.name not in materials:
                new=mat.copy()
                new.name=mat.name.replace('Rover200R8','Rover400R8')
                materials[mat.name]=new
            slot.material=materials[mat.name]
        tag=src.name.removeprefix('Rover200R8_')
        if tag in ('Cabin','HatchGlass','QuarterGlass_L','QuarterGlass_R'):
            for v in ob.data.vertices:
                if v.co.y>1.235:
                    v.co.y=1.235+(v.co.y-1.235)*.63
            if tag=='HatchGlass':
                ob.name='Rover400R8_RearScreen'
        elif tag=='Hull':
            for v in ob.data.vertices:
                y=v.co.y
                if y>1.61:
                    v.co.y += .150*min(1,(y-1.61)/.48)
                    if v.co.z>.85:
                        t=min(1,(y-1.61)/.48)
                        v.co.z += t*(.97-v.co.z)
        elif tag in ('Bumper_R','BumperInsert_R','Plate_R','RearLampPanel') or tag.startswith(('Taillamp','TailAmber','ReverseLamp')):
            for v in ob.data.vertices:
                v.co.y+=.150
        elif 'StripRearWing' in tag:
            for v in ob.data.vertices:
                if v.co.y>1.65:
                    v.co.y+=.150*(v.co.y-1.65)/(.37)
    # The rear lamps' pale upper lens follows the supplied saloon photograph.
    pale=materials['Rover200R8Lamp']
    for ob in scene.objects:
        if 'TailAmber' in ob.name:
            ob.data.materials.clear()
            ob.data.materials.append(pale)
    tail=materials['Rover200R8Tail']
    for sign, side in ((1,'L'),(-1,'R')):
        lib.add_boxes('Rover400R8_TailWrap_'+side,
                      [((sign*.795,2.088,.777,.036,.265,.229),0)], [tail])
        lib.add_boxes('Rover400R8_TailWrapUpper_'+side,
                      [((sign*.815,2.088,.845,.016,.265,.078),0)], [pale])
    scene['reference_images']='r8-400-1.jpg; r8-400-2.jpg'
    scene['variant']='200 R8 source cloned; rear overhang +0.150 m; notchback'
    scene['glazing_offset_m']=.015
    colours=[['FlameRed',[.52,.09,.09]],['SilverLeaf',[.55,.56,.57]],['WhiteDiamond',[.88,.88,.86]],['MoonrakerBlue',[.10,.16,.30]]]
    with open(os.path.join(ROOT,'citycars','rover-400-r8-colours.json'),'w') as f:
        json.dump(colours,f,indent=2)
    bpy.context.view_layer.update()
    report()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def report():
    obs=sorted([o for o in bpy.context.scene.objects if o.type=='MESH'],key=lambda o:o.name)
    data=[dict(object=o.name,bounds_xyz_minmax=bounds(o),vertices=len(o.data.vertices),faces=len(o.data.polygons)) for o in obs]
    with open(os.path.join(BASE,'ai','temp','rover-400-r8-object-bounds.json'),'w') as f:
        json.dump(data,f,indent=2)
    print('OBJECTS',len(obs),'GLASS',bpy.data.materials['Rover400R8Glass'].diffuse_color[:])
    return data

def export():
    lib=helpers().library()
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    originals={o: [v.co.copy() for v in o.data.vertices] for o in obs}
    try:
        for o in bpy.context.scene.objects:
            o.select_set(False)
        for o in obs:
            for v in o.data.vertices:
                v.co.x*=lib.FX
                v.co.y*=lib.FY
                v.co.z*=lib.FZ
            o.select_set(True)
        bpy.context.view_layer.objects.active=obs[0]
        bpy.context.view_layer.update()
        bpy.ops.wm.collada_export(filepath=DAE,selected=True,check_existing=False)
        print('DAE_OBJECTS',len(obs))
    finally:
        for o,coords in originals.items():
            for v,co in zip(o.data.vertices,coords):
                v.co=co
        bpy.context.view_layer.update()
    assert all(v.co==co for o,coords in originals.items() for v,co in zip(o.data.vertices,coords))
    report()

def captures():
    h=helpers()
    scene=bpy.context.scene
    try: scene.render.engine='BLENDER_WORKBENCH'
    except TypeError as e: raise RuntimeError(str(e))
    sh=scene.display.shading
    h.enum(sh,'light','STUDIO')
    h.enum(sh,'color_type','MATERIAL')
    sh.show_shadows=True
    sh.show_cavity=True
    h.enum(sh,'background_type','WORLD')
    if not scene.world:
        scene.world=bpy.data.worlds.new('Rover400R8DiagnosticWorld')
    scene.world.color=(.19,.19,.19)
    scene.render.resolution_x=1000
    scene.render.resolution_y=700
    scene.render.resolution_percentage=100
    h.enum(scene.render.image_settings,'file_format','PNG')
    camera=bpy.data.objects.new('Rover400R8DiagnosticCamera',bpy.data.cameras.new('Rover400R8DiagnosticCamera'))
    scene.collection.objects.link(camera)
    scene.camera=camera
    target=Vector((0,.075,.71))
    views=[('r8-400-1',(7,-8,2.8)),('r8-400-2',(7,8,2.8))]
    views += [('turn-'+str(i),(9*math.sin(i*math.pi/4),-9*math.cos(i*math.pi/4),3.1)) for i in range(8)]
    for stem,eye in views:
        camera.location=target+Vector(eye)
        camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        h.enum(camera.data,'type','PERSP')
        camera.data.lens=52
        scene.render.filepath=os.path.join(REF,'model-'+stem+'-final.png')
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(camera,do_unlink=True)
    print('CAPTURES_COMPLETE')
