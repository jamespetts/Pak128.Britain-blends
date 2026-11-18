"""Fixed Rover P6 mesh derived from the four supplied P6 photographs."""
import bpy
import bmesh
import math
import rover_p4_75_mesh as primitives
from mathutils import Vector
from mathutils.bvhtree import BVHTree

P = "RoverP6"
primitives.P = P
material = primitives.material
mesh = primitives.mesh
box = primitives.box
disc = primitives.disc
loft = primitives.loft
join = primitives.join
normals = primitives.normals

CABIN = [
    (-.75,.774,.87,.925,.737,.965),
    (-.36,.774,.87,.925,.660,1.360),
    (-.16,.774,.87,.925,.659,1.392),
    (.65,.774,.87,.925,.659,1.397),
    (.98,.774,.87,.925,.670,1.365),
    (1.45,.774,.87,.925,.732,.965),
]


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint",(.10,.19,.12))
    chrome = material("Chrome",(.67,.71,.73),.7)
    dark = material("Dark",(.012,.016,.018))
    rubber = material("Rubber",(.021,.023,.025))
    lamp = material("Lamp",(.90,.91,.83))
    tail = material("Tail",(.60,.025,.018))
    amber = material("Amber",(.92,.33,.025))
    badge = material("Badge",(.53,.035,.023))
    material("Glass",(.11,.22,.30))
    body = loft("Body",[
        (-2.23,.770,.30,.80,.760,.925),
        (-2.10,.827,.275,.845,.800,.950),
        (-1.50,.8415,.265,.870,.807,.969),
        (-.75,.8415,.265,.875,.800,.969),
        (.55,.8415,.265,.875,.800,.962),
        (1.38,.8415,.275,.870,.800,.955),
        (2.08,.815,.30,.840,.785,.930),
        (2.23,.762,.32,.790,.750,.900),
    ],paint)
    # Shallow outer arches leave the tyres overlapping the inner body volume.
    for y in (-1.34,1.327):
        for s in (-1,1):
            cut = disc("ArchCut",(s*.88,y,.315),.344,.30,dark,(0,math.pi/2,0))
            bpy.context.view_layer.objects.active = body
            mod = body.modifiers.new("WheelArch",'BOOLEAN')
            mod.object = cut
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cut,do_unlink=True)
    parts = [body,loft("Cabin",CABIN,paint)]
    for s in (-1,1):
        # Thin full-length waist strip and four-door divisions.
        parts.append(box("Waist",(s*.839,.04,.700),(.012,3.92,.019),chrome,.003))
        for y in (-.63,.39,1.35):
            parts.append(box("DoorSeam",(s*.843,y,.595),(.006,.009,.54),dark))
        for y in (.23,1.15):
            parts.append(box("Handle",(s*.846,y,.896),(.020,.135,.022),chrome,.006))
    parts.append(mesh("BonnetShield",
        [(-.035,-1.98,.962),(.035,-1.98,.962),(.027,-1.90,.964),
         (0,-1.87,.965),(-.027,-1.90,.964)],[(0,1,2,3,4)],badge))
    join(parts,"Body")
    for i,(y,s) in enumerate((y,s) for y in (-1.34,1.327) for s in (-1,1)):
        tyre = disc("Tyre",(s*.724,y,.315),.315,.198,rubber,(0,math.pi/2,0))
        rim = disc("Rim",(s*.825,y,.315),.222,.012,chrome,(0,math.pi/2,0))
        inset = disc("RimInset",(s*.833,y,.315),.169,.010,dark,(0,math.pi/2,0))
        cap = disc("Hub",(s*.840,y,.315),.132,.014,chrome,(0,math.pi/2,0))
        join([tyre,rim,inset,cap],"Wheel"+str(i+1))
    bumpers = []
    for y in (-2.236,2.236):
        bumpers.append(box("Bumper",(0,y,.418),(1.63,.10,.080),chrome,.024))
        for x in (-.51,.51):
            bumpers.append(box("Overrider",(x,y,.455),(.067,.102,.20),chrome,.017))
    join(bumpers,"Bumpers")
    grille = [box("GrilleBacking",(0,-2.236,.745),(1.49,.038,.267),dark,.012)]
    for z in (.624,.865):
        grille.append(box("GrilleFrame",(0,-2.260,z),(1.49,.014,.013),chrome))
    for z in (.66,.71,.76,.81):
        grille.append(box("GrilleSlat",(0,-2.262,z),(.720,.014,.007),chrome))
    for x in (-.36,-.12,.12,.36):
        grille.append(box("GrilleBar",(x,-2.263,.745),(.007,.014,.236),chrome))
    join(grille,"Grille")
    heads = []
    for x in (-.635,-.437,.437,.635):
        heads.append(disc("HeadRim",(x,-2.261,.748),.095,.022,chrome,(math.pi/2,0,0)))
        heads.append(disc("HeadGlass",(x,-2.276,.748),.080,.012,lamp,(math.pi/2,0,0)))
    for x in (-.766,.766):
        heads.append(box("Indicator",(x,-2.250,.756),(.055,.038,.195),chrome,.014))
        heads.append(box("IndicatorAmber",(x,-2.273,.730),(.040,.012,.077),amber,.009))
    join(heads,"Headlamps")
    tails = []
    for x in (-.716,.716):
        tails.append(box("TailRim",(x,2.212,.735),(.105,.065,.298),chrome,.026))
        tails.append(box("TailAmber",(x,2.250,.826),(.075,.016,.081),amber,.018))
        tails.append(box("TailRed",(x,2.251,.735),(.075,.016,.095),tail,.009))
        tails.append(box("TailClear",(x,2.251,.647),(.075,.016,.061),lamp,.009))
    join(tails,"Taillamps")
    join([box("FrontPlate",(0,-2.277,.458),(.46,.018,.13),dark,.006),
          box("RearPlate",(0,2.235,.742),(.46,.022,.13),dark,.006)],"Plates")
    mirrors = []
    for s in (-1,1):
        mirrors.append(box("MirrorStem",(s*.735,-1.12,1.000),(.030,.033,.10),chrome,.006))
        mirrors.append(box("Mirror",(s*.747,-1.12,1.055),(.133,.055,.071),chrome,.015))
    join(mirrors,"Mirrors")
    for o in bpy.context.scene.objects:
        normals(o)
    bpy.context.scene.unit_settings.scale_length = 1
    print("P6_BASE",len(bpy.context.scene.objects))


def interp(y):
    for a,b in zip(CABIN,CABIN[1:]):
        if a[0]-.0001 <= y <= b[0]+.0001:
            t = (y-a[0])/(b[0]-a[0])
            return [a[i]+t*(b[i]-a[i]) for i in range(1,6)]
    raise ValueError(y)


def upper(y,x):
    w,b,sh,t,z = interp(y)
    f = abs(x)/t
    return z-(.008*f/.78 if f <= .78 else .008+.037*(f-.78)/.22)


def side(y,z):
    w,b,sh,t,zt = interp(y)
    return w+(t-w)*(z-sh)/(zt-.045-sh)


def glazing():
    """Build independent panes last, then project them 17 mm outside the body."""
    glass = bpy.data.materials[P+"Glass"]
    chrome = bpy.data.materials[P+"Chrome"]
    panels = []
    def panel(name,points):
        c = sum((Vector(p) for p in points),Vector())/len(points)
        inner = [c+(Vector(p)-c)*.965 for p in points]
        n = len(points)
        panels.append(mesh(name+"Trim",points+[tuple(p) for p in inner],
            [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],chrome))
        panels.append(mesh(name,[tuple(p) for p in inner],[tuple(range(n))],glass))
    # Broad single-piece front screen.
    panel("Windscreen",[
        (-.675,-.690,upper(-.690,-.675)),(0,-.690,upper(-.690,0)),
        (.675,-.690,upper(-.690,.675)),(.598,-.385,upper(-.385,.598)),
        (0,-.385,upper(-.385,0)),(-.598,-.385,upper(-.385,-.598))])
    for s in (-1,1):
        def points(yzs):
            return [(s*side(y,z),y,z) for y,z in yzs]
        panel("FrontQuarter",points([(-.648,.985),(-.378,1.287),(-.318,.985)]))
        panel("FrontSide",points([(-.286,.985),(-.329,1.299),(.325,1.326),(.325,.985)]))
        panel("RearSide",points([(.385,.985),(.385,1.326),(.949,1.299),(1.233,.985)]))
    panel("RearWindow",[
        (-.601,1.033,upper(1.033,-.601)),(0,1.033,upper(1.033,0)),
        (.601,1.033,upper(1.033,.601)),(.654,1.368,upper(1.368,.654)),
        (0,1.368,upper(1.368,0)),(-.654,1.368,upper(1.368,-.654))])
    o = join(panels,"Glazing")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
    bm.to_mesh(o.data)
    bm.free()
    body = bpy.data.objects[P+"Body"]
    tree = BVHTree.FromPolygons(
        [body.matrix_world @ v.co for v in body.data.vertices],
        [list(p.vertices) for p in body.data.polygons])
    inv = o.matrix_world.inverted()
    for v in o.data.vertices:
        near,n,idx,d = tree.find_nearest(o.matrix_world @ v.co)
        v.co = inv @ (near+n*.017)
    o.data.update()
    distances = []
    for v in o.data.vertices:
        q = o.matrix_world @ v.co
        near,n,idx,d = tree.find_nearest(q)
        distances.append((q-near).dot(n))
    print("P6_GLAZING_CLEARANCE",min(distances),max(distances))


def export_check(filepath):
    primitives.P = P
    return primitives.export_check(filepath)
