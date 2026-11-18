"""Photo-referenced Stage A R8 shell; diagnostic captures are not pak renders."""
import bpy
import bmesh
import math
import os
import json
import importlib.util
from mathutils import Vector

ROOT = os.path.dirname(__file__)
BASE = os.path.dirname(os.path.dirname(ROOT))
OUT = os.path.join(ROOT, 'citycars', '4.5')
REF = os.path.join(ROOT, 'citycars', 'references', 'rover-200-r8')
MASTER = os.path.join(OUT, 'rover-200-r8.blend')
DAE = os.path.join(OUT, 'rover-200-r8.dae')

def library():
    spec = importlib.util.spec_from_file_location('r8_car_library', os.path.join(ROOT, 'car_builder.py'))
    lib = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lib)
    return lib

def enum(owner, prop, value):
    values = [i.identifier for i in owner.bl_rna.properties[prop].enum_items]
    if value not in values:
        raise RuntimeError((prop, value, values))
    setattr(owner, prop, value)

def build():
    lib = library()
    s = lib.SPECS['rover_200_r8']
    old = bpy.data.scenes.get('Rover200R8StageA')
    if old:
        for ob in list(old.objects):
            if ob.name.startswith('Rover200R8'):
                bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.scenes.remove(old)
    scene = bpy.data.scenes.new('Rover200R8StageA')
    bpy.context.window.scene = scene
    enum(scene.unit_settings, 'system', 'METRIC')
    scene.unit_settings.scale_length = 1
    p = s['prefix']
    paint = lib.material(p+'Paint', (.10,.16,.30,1))
    glass = lib.material(p+'Glass', (0,0,0,1), roughness=.8)
    grey = lib.material(p+'LowerCladding', (.19,.185,.17,1))
    black = lib.material(p+'BlackTrim', (.015,.015,.015,1))
    red = lib.material(p+'RedInsert', (.50,.025,.035,1))
    lamp = lib.material(p+'Lamp', (.85,.86,.78,1))
    amber = lib.material(p+'Amber', (.70,.19,.015,1))
    tail = lib.material(p+'Tail', (.48,.012,.018,1))
    hub = lib.material(p+'Hub', (.53,.53,.51,1))
    tyre = lib.material(p+'Tyre', (.012,.012,.012,1))
    white = lib.material(p+'FrontPlate', (.88,.88,.83,1))
    yellow = lib.material(p+'RearPlate', (.85,.66,.035,1))
    def mesh(tag, v, f, mats, mi=None):
        return lib.add_mesh(p+'_'+tag,v,f,mats,mi or [0]*len(f))
    def box(tag, args, mat, bevel=0):
        ob = lib.add_boxes(p+'_'+tag, [(args,0)], [mat])
        if bevel:
            mod=ob.modifiers.new('Rounded edges','BEVEL')
            mod.width=bevel
            mod.segments=3
            bpy.context.view_layer.objects.active=ob
            bpy.ops.object.modifier_apply(modifier=mod.name)
        return ob
    # Ten-sided cross sections: rounded shoulder and bonnet crown.
    verts=[]; faces=[]; inds=[]
    for y,w,z in s['body_stations']:
        verts += [(0,y,.21),(.94*w,y,.23),(w,y,.40),
                  (w,y,.65),(.99*w,y,z-.075),(.90*w,y,z-.01),
                  (0,y,z),(-.90*w,y,z-.01),(-.99*w,y,z-.075),
                  (-w,y,.65),(-w,y,.40),(-.94*w,y,.23)]
    n=12
    for k in range(len(s['body_stations'])-1):
        for j in range(n):
            faces.append((k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j))
            inds.append(1 if j in (0,1,2,9,10,11) else 0)
    faces.extend([tuple(range(n-1,-1,-1)),tuple((len(s['body_stations'])-1)*n+j for j in range(n))])
    inds.extend([0,0])
    hull=mesh('Hull',verts,faces,[paint,grey],inds)
    # Actual wheel openings: subtract cylinders rather than draw tyres over sides.
    for cy in (-1.260,1.290):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.315, depth=2.2, location=(0,cy,.285),rotation=(0,math.pi/2,0))
        cutter=bpy.context.object
        cutter.name=p+'_TemporaryArch'
        mod=hull.modifiers.new('Wheel opening','BOOLEAN')
        enum(mod,'operation','DIFFERENCE')
        mod.object=cutter
        bpy.context.view_layer.objects.active=hull
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter,do_unlink=True)
    mod=hull.modifiers.new('Rounded R8 shoulders','BEVEL')
    mod.width=.035
    mod.segments=3
    bpy.context.view_layer.objects.active=hull
    bpy.ops.object.modifier_apply(modifier=mod.name)
    # Cabin is fully painted support; each window is an independent proud panel.
    rows=s['roof_stations']
    cv=[]
    for y,z,w in rows:
        base=.944+(y+1)*.018
        cv += [(-.779,y,base),(-w,y,z), (0,y,z+.010), (w,y,z),(.779,y,base)]
    cf=[]
    for i in range(len(rows)-1):
        for j in range(4):
            cf.append((i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j))
        cf.append((i*5,(i+1)*5,(i+1)*5+4,i*5+4))
    cf += [tuple(range(4,-1,-1)),tuple((len(rows)-1)*5+j for j in range(5))]
    mesh('Cabin',cv,cf,[paint])
    def panel(tag, points, offset):
        front=[tuple(Vector(v)+Vector(offset)) for v in points]
        back=[tuple(Vector(v)+Vector(offset)*.05) for v in points]
        n=len(points)
        fs=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
        fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        return mesh(tag,front+back,fs,[glass])
    # Screen sampled across its crowned roof boundary.
    panel('Windscreen',[(-.730,-.965,.968),(0,-.965,.978),(.730,-.965,.968),
                        (.650,-.493,1.348),(0,-.493,1.358),(-.650,-.493,1.348)],(0,-.012,.009))
    panel('HatchGlass',[(-.650,1.089,1.343),(0,1.089,1.353),(.650,1.089,1.343),
                       (.724,1.785,1.025),(0,1.785,1.035),(-.724,1.785,1.025)],(0,.012,.009))
    def roof(y):
        for (ya,za,wa),(yb,zb,wb) in zip(rows,rows[1:]):
            if ya <= y <= yb:
                t=(y-ya)/(yb-ya)
                return za*(1-t)+zb*t,wa*(1-t)+wb*t
        raise ValueError(y)
    def sidepoint(y,z,sign):
        top,w=roof(y)
        base=.944+(y+1)*.018
        x=.779+(w-.779)*(z-base)/(top-base)
        return (sign*x,y,z)
    for sign,side in ((1,'L'),(-1,'R')):
        shapes=[
            ('FrontDoorGlass',[(-.900,.986),(-.450,1.336),(.225,1.354),(.225,.993)]),
            ('RearDoorGlass',[(.325,.996),(.325,1.354),(.985,1.332),(1.190,1.005)]),
            ('QuarterGlass',[(1.270,1.010),(1.085,1.310),(1.690,1.042)])]
        for tag,shape in shapes:
            panel(tag+'_'+side,[sidepoint(y,z,sign) for y,z in shape],(sign*.015,0,0))
        box('Mirror_'+side,(sign*.855,-.755,1.005,.235,.23,.14),black,.035)
        # Broad grey lower panels retain the body silhouette; raised strips stop at arches.
        for tag,ya,yb in [('FrontWing',-2.02,-1.60),('Doors',-.91,.94),('RearWing',1.65,2.02)]:
            box('RubbingStrip'+tag+'_'+side,(sign*.835,(ya+yb)/2,.655,.025,yb-ya,.055),grey,.012)
            box('RedStrip'+tag+'_'+side,(sign*.850,(ya+yb)/2,.657,.012,yb-ya-.025,.017),red,.005)
        for yy in (.10,1.12):
            box('Handle_'+side+'_'+str(yy),(sign*.829,yy,.858,.020,.165,.040),paint,.012)
        # Five-door seams below the separate B and C window pillars.
        for yy in (.275,1.235):
            box('DoorSeam_'+side+'_'+str(yy),(sign*.841,yy,.800,.006,.009,.250),black)
    for tag,cy,sign in [('FL',-1.260,1),('FR',-1.260,-1),('RL',1.290,1),('RR',1.290,-1)]:
        lib.build_wheel(p+'_Wheel_'+tag,sign*.795,cy,.285,.285,.175,[tyre,hub])
    for end,sy in [('F',-1),('R',1)]:
        box('Bumper_'+end,(0,sy*2.025,.435,1.570,.170,.300),grey,.080)
        box('BumperInsert_'+end,(0,sy*2.103,.518,1.430,.014,.023),red,.006)
    box('Plate_F',(0,-2.116,.425,.360,.012,.105),white,.008)
    box('Plate_R',(0,2.103,.724,.410,.014,.115),yellow,.008)
    # Pre-facelift nose: no tall chromed radiator grille.
    box('Grille',(0,-2.098,.721,.680,.025,.030),black,.007)
    box('Badge',(0,-2.105,.795,.052,.014,.067),red,.008)
    for sign,side in [(1,'L'),(-1,'R')]:
        box('Headlamp_'+side,(sign*.543,-2.081,.752,.365,.040,.117),lamp,.020)
        box('Indicator_'+side,(sign*.737,-2.044,.752,.115,.076,.117),lamp,.021)
        box('Taillamp_'+side,(sign*.579,2.076,.777,.350,.049,.229),tail,.022)
        box('TailAmber_'+side,(sign*.579,2.103,.845,.345,.018,.078),amber,.011)
        box('ReverseLamp_'+side,(sign*.380,2.104,.845,.105,.019,.078),lamp,.008)
    box('RearLampPanel',(0,2.083,.735,.650,.024,.255),black,.015)
    box('Spoiler',(0,1.988,1.012,1.540,.220,.055),paint,.022)
    # Keep the number plate forward of the recess.
    bpy.context.view_layer.update()
    scene['reference_images']='r8-200-1.jpg; r8-200-2.jpg'
    scene['variant']='pre-facelift five-door R8; new shell'
    scene['glazing_offset_m']=.015
    os.makedirs(OUT,exist_ok=True)
    colours=[['FlameRed',[.52,.09,.09]],['SilverLeaf',[.55,.56,.57]],
             ['WhiteDiamond',[.88,.88,.86]],['MoonrakerBlue',[.10,.16,.30]]]
    with open(os.path.join(ROOT,'citycars','rover-200-r8-colours.json'),'w') as f:
        json.dump(colours,f,indent=2)
    report()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def report():
    lib=library()
    obs=sorted([o for o in bpy.context.scene.objects if o.type=='MESH'],key=lambda o:o.name)
    result=[{'object':o.name,'bounds_xyz_minmax':lib.world_bbox(o),
             'vertices':len(o.data.vertices),'faces':len(o.data.polygons)} for o in obs]
    path=os.path.join(BASE,'ai','temp','rover-200-r8-object-bounds.json')
    with open(path,'w') as f: json.dump(result,f,indent=2)
    print('R8_OBJECTS',len(obs),'BOUNDS_REPORT',path)
    print('GLASS',bpy.data.materials['Rover200R8Glass'].diffuse_color[:])
    return result

def export():
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    lib=library()
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs:
            for v in o.data.vertices:
                v.co.x*=lib.FX; v.co.y*=lib.FY; v.co.z*=lib.FZ
            o.select_set(True)
        bpy.context.view_layer.objects.active=obs[0]
        bpy.context.view_layer.update()
        bpy.ops.wm.collada_export(filepath=DAE,selected=True,check_existing=False)
        print('EXPORTED',DAE,'objects',len(obs))
    finally:
        for o in obs:
            for v in o.data.vertices:
                v.co.x/=lib.FX; v.co.y/=lib.FY; v.co.z/=lib.FZ
        bpy.context.view_layer.update()
    report()

def captures():
    scene=bpy.context.scene
    # Workbench diagnostic images only, never pakset output.
    try: scene.render.engine='BLENDER_WORKBENCH'
    except TypeError as e: raise RuntimeError(str(e))
    sh=scene.display.shading
    enum(sh,'light','STUDIO')
    enum(sh,'color_type','MATERIAL')
    sh.show_shadows=True
    sh.show_cavity=True
    enum(sh,'background_type','WORLD')
    scene.world=bpy.data.worlds.new('Rover200R8DiagnosticWorld')
    scene.world.color=(.19,.19,.19)
    scene.render.resolution_x=1000
    scene.render.resolution_y=700
    scene.render.resolution_percentage=100
    enum(scene.render.image_settings,'file_format','PNG')
    camera=bpy.data.objects.new('Rover200R8DiagnosticCamera',bpy.data.cameras.new('Rover200R8DiagnosticCamera'))
    scene.collection.objects.link(camera)
    scene.camera=camera
    target=Vector((0,0,.71))
    views=[('r8-200-1', (7,-8,2.8)),('r8-200-2',(-7,8,2.8))]
    views += [('turn-'+str(i),(9*math.sin(i*math.pi/4),-9*math.cos(i*math.pi/4),3.1)) for i in range(8)]
    for stem,eye in views:
        camera.location=target+Vector(eye)
        camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        enum(camera.data,'type','PERSP')
        camera.data.lens=52
        scene.render.filepath=os.path.join(REF,'model-'+stem+'-final.png')
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(camera,do_unlink=True)
    print('DIAGNOSTIC_CAPTURES_COMPLETE')
