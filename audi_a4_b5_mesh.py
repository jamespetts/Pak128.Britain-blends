"""Photograph-referenced Audi A4 B5 geometry, executed in the live 4.5 editor."""
import bpy
import bmesh
import math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

P = "AudiA4B5"
# y, half width, shoulder height, roof/deck half width, roof/deck height.
STATIONS = [
    (-2.230, .715, .690, .650, .825),
    (-2.095, .823, .800, .730, .885),
    (-1.700, .856, .855, .775, .930),
    (-1.020, .8665, .930, .775, .995),
    (-.720, .8665, .955, .730, 1.175),
    (-.290, .856, .966, .665, 1.385),
    (.180, .852, .970, .666, 1.415),
    (.720, .853, .975, .651, 1.390),
    (1.160, .862, .978, .710, 1.180),
    (1.530, .860, .975, .772, 1.015),
    (1.990, .829, .950, .775, 1.005),
    (2.230, .744, .870, .700, .963),
]

def mat(suffix, rgb, metal=0):
    name=P+suffix
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True
    node=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value=(*rgb,1)
    node.inputs['Metallic'].default_value=metal
    node.inputs['Roughness'].default_value=.34
    m.diffuse_color=(*rgb,1)
    return m

def mesh(name,vs,fs,material):
    me=bpy.data.meshes.new(P+name)
    me.from_pydata(vs,[],fs); me.update()
    ob=bpy.data.objects.new(P+name,me)
    bpy.context.collection.objects.link(ob); me.materials.append(material)
    normals(ob)
    return ob

def normals(ob):
    bm=bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data); bm.free()

def join(obs,name):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs: ob.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1: bpy.ops.object.join()
    obs[0].name=P+name
    return obs[0]

def box(name,loc,size,material,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    ob=bpy.context.object; ob.name=P+name
    ob.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    ob.data.materials.append(material)
    if bevel:
        mod=ob.modifiers.new("RoundedEdges",'BEVEL'); mod.width=bevel; mod.segments=2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob

def props(y):
    for a,b in zip(STATIONS,STATIONS[1:]):
        if a[0]<=y<=b[0]:
            t=(y-a[0])/(b[0]-a[0])
            return [a[i]*(1-t)+b[i]*t for i in range(1,5)]
    raise ValueError(y)

def side(s,y,t):
    w,sh,tw,top=props(y)
    return (s*(w*(1-t)+tw*t),y,sh*(1-t)+(top-.025)*t)

def top(y,f):
    w,sh,tw,z=props(y)
    # Match the crown breaks of the supporting body exactly.
    drop=max(0,(abs(f)-.60)/.40)*.025
    return (tw*f,y,z-drop)

def panel(name,points,material,tree,offset=.009,inside=-.006):
    outer=[]; inner=[]
    for p in points:
        q,n,_,_=tree.find_nearest(Vector(p))
        outer.append(tuple(q+n*offset)); inner.append(tuple(q+n*inside))
    n=len(points)
    return mesh(name,outer+inner,[tuple(range(n)),tuple(reversed(range(n,n*2)))]+
                [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],material)

def build_shell():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=mat('Paint',(.64,.66,.67),.25)
    rubber=mat('Rubber',(.022,.024,.028))
    alloy=mat('Alloy',(.53,.56,.59),.65)
    dark=mat('Dark',(.018,.023,.03))
    white=mat('Headlamp',(.80,.86,.89),.1)
    red=mat('Tail',(.58,.025,.025))
    amber=mat('Amber',(.88,.25,.025))
    plate=mat('Plate',(.86,.87,.80))
    yellow=mat('RearPlate',(.91,.63,.04))
    vs=[]
    for y,w,sh,tw,z in STATIONS:
        vs.extend([(-w*.96,y,.23),(-w,y,.43),(-w,y,sh),
                   (-tw,y,z-.025),(-tw*.60,y,z),(tw*.60,y,z),
                   (tw,y,z-.025),(w,y,sh),(w,y,.43),(w*.96,y,.23)])
    fs=[tuple(reversed(range(10)))]
    for j in range(len(STATIONS)-1):
        for k in range(10):
            fs.append((j*10+k,j*10+(k+1)%10,(j+1)*10+(k+1)%10,(j+1)*10+k))
    fs.append(tuple(range(len(vs)-10,len(vs))))
    body=mesh('Body',vs,fs,paint)
    wheels=[]
    for y in (-1.355,1.260):
        for s in (-1,1):
            # Arch cut is shallow: tyre inner side penetrates the arch backing.
            bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.322,depth=.24,
                location=(s*.862,y,.300),rotation=(0,math.pi/2,0))
            cutter=bpy.context.object
            bpy.context.view_layer.objects.active=body
            mod=body.modifiers.new('Arch','BOOLEAN'); mod.object=cutter
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cutter,do_unlink=True)
            bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.300,depth=.190,
                location=(s*.775,y,.300),rotation=(0,math.pi/2,0))
            tyre=bpy.context.object; tyre.data.materials.append(rubber)
            bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.207,depth=.010,
                location=(s*.873,y,.300),rotation=(0,math.pi/2,0))
            hub=bpy.context.object; hub.data.materials.append(alloy)
            wheels.append(join([tyre,hub],'Wheel'+str(len(wheels)+1)))
    bpy.context.view_layer.objects.active=body
    bevel=body.modifiers.new('SoftBodyEdges','BEVEL')
    bevel.width=.027; bevel.segments=2
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    tree=BVHTree.FromPolygons([v.co for v in body.data.vertices],
                             [list(p.vertices) for p in body.data.polygons])
    bump=[]
    for y in (-2.19,2.19):
        bump.append(box('Bumper',(0,y,.43),(1.53,.096,.20),paint,.065))
        bump.append(box('LowerTrim',(0,y,.315),(1.46,.096,.09),dark,.025))
    join(bump,'Bumpers')
    heads=[];tails=[]
    for s in (-1,1):
        heads.append(panel('Headlamp',[(s*.37,-2.231,.700),(s*.67,-2.231,.700),
            (s*.731,-2.231,.735),(s*.709,-2.231,.796),
            (s*.37,-2.231,.812)],white,tree))
        tails.append(panel('TailFace',[(s*.46,2.231,.65),(s*.70,2.231,.65),
            (s*.70,2.231,.90),(s*.46,2.231,.90)],red,tree))
        for a,b in [(1.98,2.095),(2.095,2.22)]:
            xa=props(a)[0]; xb=props(b)[0]
            tails.append(panel('TailWrap',[(s*xa,a,.66),(s*xb,b,.66),
                (s*xb,b,.89),(s*xa,a,.91)],red,tree))
            tails.append(panel('TailAmber',[(s*xa,a,.855),(s*xb,b,.84),
                (s*xb,b,.89),(s*xa,a,.91)],amber,tree,.012,.004))
    join(heads,'Headlamps');join(tails,'Taillamps')
    grille=[panel('Grille',[(-.33,-2.23,.69),(.33,-2.23,.69),
        (.36,-2.21,.842),(-.36,-2.21,.842)],dark,tree,.013,-.004)]
    # Four separate intersecting rings, joined with the grille object.
    for x in (-.105,-.035,.035,.105):
        v=[];f=[]
        for i in range(16):
            a=i*math.tau/16
            for r in (.043,.031):
                v.append((x+r*math.cos(a),-2.246,.773+r*.77*math.sin(a)))
        for i in range(16): f.append((i*2,(i*2+2)%32,(i*2+3)%32,i*2+1))
        grille.append(mesh('Ring',v,f,alloy))
    join(grille,'Grille')
    join([box('FrontPlate',(0,-2.242,.519),(.43,.008,.105),plate,.008),
          box('RearPlate',(0,2.242,.725),(.43,.008,.110),yellow,.008)],'Plates')
    mirrors=[]
    for s in (-1,1):
        mirrors.append(box('Mirror',(s*.825,-.78,1.025),(.13,.20,.12),paint,.035))
    join(mirrors,'Mirrors')
    bpy.context.scene.unit_settings.scale_length=1
    print('SHELL_BUILT',len(bpy.context.scene.objects))

def build_glazing():
    body=bpy.data.objects[P+'Body']
    tree=BVHTree.FromPolygons([v.co for v in body.data.vertices],
                             [list(p.vertices) for p in body.data.polygons])
    glass=mat('Glass',(.055,.100,.135),.12)
    panels=[]
    # Glazing is built LAST. Both surfaces remain 12–18 mm outside the paint.
    def add(name,pts):
        panels.append(panel(name,pts,glass,tree,.018,.012))
    for a,b in [(-.965,-.720),(-.720,-.290)]:
        # Six-point strips retain the crown and station boundary.
        add('Windscreen',[top(a,-.91),top(a,-.60),top(a,.60),top(a,.91),
                          top(b,.91),top(b,.60),top(b,-.60),top(b,-.91)])
    for a,b in [(.79,1.16),(1.16,1.48)]:
        add('RearScreen',[top(a,-.90),top(a,-.60),top(a,.60),top(a,.90),
                          top(b,.90),top(b,.60),top(b,-.60),top(b,-.90)])
    for s in (-1,1):
        add('FrontDoorWindow',[side(s,-.91,.06),side(s,-.70,.87),
            side(s,-.31,.93),side(s,.08,.93),side(s,.08,.07)])
        add('RearDoorWindow',[side(s,.17,.07),side(s,.17,.93),
            side(s,.68,.93),side(s,1.02,.70),side(s,1.02,.07)])
        add('QuarterWindow',[side(s,1.08,.07),side(s,1.08,.70),
            side(s,1.41,.08)])
    ob=join(panels,'Glazing')
    ob['panel_surface_offset_m']=[.012,.018]
    print('GLAZING_BUILT',len(panels),'panels;',len(bpy.context.scene.objects),'objects')

def export_pak(path):
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    state=[(o,o.data,o.matrix_world.copy()) for o in obs]
    scale=Matrix.Diagonal((.70942,.56754,.70942,1))
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for o,original,matrix in state:
            o.data=original.copy()
            o.data.transform(scale @ matrix)
            o.matrix_world=Matrix.Identity(4)
            o.select_set(True)
        bpy.context.view_layer.update()
        bpy.ops.wm.collada_export(filepath=str(path),selected=True,check_existing=False)
    finally:
        for o,original,matrix in state:
            temp=o.data; o.data=original; o.matrix_world=matrix
            bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
