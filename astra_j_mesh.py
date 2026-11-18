"""Fixed low-poly Astra J mesh operations; run in the live Blender 4.5 editor."""
import bpy
import math
from mathutils import Vector

P = "VauxhallAstraMk6"

def material(suffix, rgb, metallic=0):
    name = P + suffix
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    n.inputs['Base Color'].default_value = (*rgb, 1)
    n.inputs['Metallic'].default_value = metallic
    n.inputs['Roughness'].default_value = .36
    m.diffuse_color = (*rgb, 1)
    return m

def mesh(name, vertices, faces, mat):
    me = bpy.data.meshes.new(P + name)
    me.from_pydata(vertices, [], faces)
    me.update()
    o = bpy.data.objects.new(P + name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return o

def loft(name, stations, mat):
    vs = []
    for y, width, bottom, shoulder, topwidth, top in stations:
        vs.extend([(-width*.86,y,bottom),(-width,y,shoulder),
                   (-topwidth,y,top),(topwidth,y,top),
                   (width,y,shoulder),(width*.86,y,bottom)])
    fs = [tuple(reversed(range(6)))]
    for j in range(len(stations)-1):
        for i in range(6):
            fs.append((j*6+i,j*6+(i+1)%6,(j+1)*6+(i+1)%6,(j+1)*6+i))
    fs.append(tuple(range(len(vs)-6,len(vs))))
    return mesh(name,vs,fs,mat)

def join(parts, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    parts[0].name = P + name
    return parts[0]

def patch(name, pts, mat):
    # Thin closed applique, projecting slightly inward.
    from mathutils.bvhtree import BVHTree
    body = bpy.data.objects.get(P+'Body')
    if body:
        tree = BVHTree.FromPolygons([v.co for v in body.data.vertices],
                                   [list(p.vertices) for p in body.data.polygons])
        projected = []
        for p in pts:
            loc, normal, index, distance = tree.find_nearest(Vector(p))
            projected.append(tuple(loc + normal*.009))
        pts = projected
    inner = [(x*.992,y*.997,z-.008) for x,y,z in pts]
    n = len(pts)
    return mesh(name,pts+inner,[tuple(range(n)),tuple(reversed(range(n,n*2)))]+
                [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)

def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint = material('Paint',(.64,.66,.67),.25)
    glass = material('Glass',(.055,.095,.12),.15)
    rubber = material('Rubber',(.022,.025,.028))
    chrome = material('Chrome',(.65,.69,.72),.7)
    dark = material('Intake',(.025,.03,.035))
    lamp = material('Lamp',(.75,.84,.88),.2)
    red = material('Tail',(.55,.018,.025))
    white = material('Plate',(.88,.89,.79))
    body = loft('Body',[
        (-2.2095,.70,.24,.57,.64,.84),
        (-2.08,.84,.24,.71,.75,.94),
        (-1.65,.895,.25,.88,.77,1.01),
        (-.99,.907,.25,.99,.76,1.09),
        (-.33,.902,.26,1.035,.665,1.48),
        (.24,.90,.26,1.055,.68,1.51),
        (.95,.895,.27,1.09,.66,1.48),
        (1.43,.878,.26,1.115,.65,1.36),
        (1.86,.84,.25,1.045,.67,1.055),
        (2.12,.79,.25,.91,.70,.94),
        (2.2095,.68,.28,.65,.62,.81)],paint)
    # Photo-calibrated wheel centres: front overhang .94 m, rear .794 m.
    wheels = []
    for y in (-1.2695,1.4155):
        for sign in (-1,1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.341, depth=.34,
                location=(sign*.865,y,.341),rotation=(0,math.pi/2,0))
            cut = bpy.context.object
            bpy.context.view_layer.objects.active = body
            mod = body.modifiers.new('WheelArch','BOOLEAN')
            mod.object = cut
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cut,do_unlink=True)
            bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.325,depth=.195,
                location=(sign*.805,y,.325),rotation=(0,math.pi/2,0))
            w=bpy.context.object
            w.name=P+'Wheel'
            w.data.materials.append(rubber)
            bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.225,depth=.009,
                location=(sign*.906,y,.325),rotation=(0,math.pi/2,0))
            hub=bpy.context.object
            hub.data.materials.append(chrome)
            wheels.append(join([w,hub],'Wheel'))
    glazing=[]
    glazing.append(patch('Windscreen',[(-.735,-.977,1.10),(.735,-.977,1.10),
        (.632,-.325,1.465),(-.632,-.325,1.465)],glass))
    for s in (-1,1):
        glazing.append(patch('SideGlass',[(s*.771,-.902,1.105),(s*.686,-.29,1.455),
            (s*.699,.25,1.48),(s*.679,.94,1.445),(s*.705,1.37,1.335),
            (s*.826,1.61,1.135),(s*.86,.6,1.10)],glass))
    glazing.append(patch('RearGlass',[(-.625,1.46,1.34),(.625,1.46,1.34),
        (.665,1.88,1.065),(-.665,1.88,1.065)],glass))
    join(glazing,'Glazing')
    heads=[]; tails=[]
    for s in (-1,1):
        heads.append(patch('Headlamp',[(s*.36,-2.15,.79),(s*.73,-2.11,.82),
            (s*.875,-1.72,.99),(s*.59,-1.94,.94)],lamp))
        tails.append(patch('TailLamp',[(s*.38,2.155,.82),(s*.72,2.15,.81),
            (s*.85,1.77,1.055),(s*.59,1.93,1.02)],red))
    join(heads,'Headlamps'); join(tails,'TailLamps')
    join([patch('LowerIntake',[(-.57,-2.184,.34),(.57,-2.184,.34),
        (.65,-2.168,.63),(-.65,-2.168,.63)],dark),
        patch('RearBumper',[(-.61,2.202,.30),(.61,2.202,.30),
        (.70,2.197,.39),(-.70,2.197,.39)],dark)],'Bumpers')
    join([patch('Grille',[(-.34,-2.206,.72),(.34,-2.206,.72),
        (.44,-2.186,.825),(-.44,-2.186,.825)],dark),
        patch('GrilleChrome',[(-.44,-2.19,.818),(.44,-2.19,.818),
        (.43,-2.188,.843),(-.43,-2.188,.843)],chrome)],'Grille')
    join([patch('PlateF',[(-.22,-2.2095,.49),(.22,-2.2095,.49),
        (.22,-2.2095,.60),(-.22,-2.2095,.60)],white),
        patch('PlateR',[(-.22,2.2095,.49),(.22,2.2095,.49),
        (.22,2.2095,.60),(-.22,2.2095,.60)],white)],'Plates')
    mirrors=[]
    for s in (-1,1):
        mirrors.append(loft('Mirror',[(-.70,.01,1.09,1.13,.01,1.18),
            (-.56,.09,1.075,1.14,.08,1.19),(-.45,.06,1.08,1.14,.05,1.17)],paint))
        for v in mirrors[-1].data.vertices: v.co.x += s*.81
    join(mirrors,'Mirrors')
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1
    bpy.ops.object.select_all(action='SELECT')
    print('ASTRA_J_BUILT',len(bpy.context.scene.objects))
