"""Fixed Rover P5B saloon mesh, referenced to p5b-a/b/c.jpg.

Metres, front -Y. Separate glazing is constructed after the body details.
"""
import bpy
import bmesh
import math
import rover_p4_75_mesh as primitives
from mathutils import Vector
from mathutils.bvhtree import BVHTree

P = "RoverP5B"
primitives.P = P
material = primitives.material
mesh = primitives.mesh
box = primitives.box
disc = primitives.disc
loft = primitives.loft
join = primitives.join
normals = primitives.normals

# Perspective-photo estimates, calibrated with the supplied wheelbase:
# bonnet about 27% of length; cabin base about 53%; short, square boot.
# The long, nearly level roof and upright pillars distinguish the saloon.
CABIN = [
    (-1.02,.805,.95,.985,.785,1.025),
    (-.66,.805,.95,.985,.713,1.420),
    (-.49,.805,.95,.985,.708,1.449),
    (.25,.805,.95,.985,.708,1.460),
    (.94,.805,.95,.985,.713,1.451),
    (1.12,.805,.95,.985,.727,1.414),
    (1.51,.801,.95,.985,.778,1.028),
]


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    primitives.P = P
    paint = material("Paint",(.10,.19,.12))
    chrome = material("Chrome",(.69,.73,.75),.7)
    dark = material("Dark",(.014,.018,.020))
    rubber = material("Rubber",(.025,.027,.030))
    lamp = material("Lamp",(.90,.93,.88))
    tail = material("Tail",(.62,.018,.013))
    amber = material("Amber",(.88,.23,.015))
    material("Glass",(.12,.24,.31))
    lower = loft("Body",[
        (-2.29,.805,.33,.875,.665,.963),
        (-2.13,.860,.30,.915,.707,.989),
        (-1.76,.889,.29,.928,.743,1.006),
        (-1.397,.884,.29,.943,.758,1.016),
        (-1.02,.857,.29,.955,.793,1.025),
        (-.45,.847,.29,.960,.798,1.024),
        (.70,.851,.29,.960,.801,1.025),
        (1.397,.878,.29,.953,.785,1.022),
        (1.65,.877,.30,.941,.777,1.015),
        (2.12,.850,.32,.903,.740,.962),
        (2.29,.809,.35,.872,.710,.913),
    ],paint)
    # The cuts remove only the outer wings. Inner tyre volumes intersect body.
    for y in (-1.397,1.397):
        for s in (-1,1):
            cut = disc("ArchCut",(s*.905,y,.342),.374,.31,dark,(0,math.pi/2,0))
            bpy.context.view_layer.objects.active = lower
            mod = lower.modifiers.new("WheelArch",'BOOLEAN')
            mod.object = cut
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cut,do_unlink=True)
    body_parts = [lower,loft("Cabin",CABIN,paint)]
    for s in (-1,1):
        # Thin, nearly straight bright waist strip, as seen in all three photos.
        points = [(s*x,y,z) for y,x,z in [
            (-2.16,.858,.818),(-1.40,.888,.877),(-.95,.859,.908),
            (.70,.855,.908),(1.61,.881,.889),(2.18,.845,.855)]]
        for a,b in zip(points,points[1:]):
            d = Vector(b)-Vector(a)
            o = box("Waist",(Vector(a)+Vector(b))/2,(.012,d.length,.013),chrome,.003)
            o.rotation_euler = d.to_track_quat('Y','Z').to_euler()
            body_parts.append(o)
        for y in (-.88,.25,1.39):
            body_parts.append(box("DoorSeam",(s*.851,y,.610),(.008,.008,.535),dark))
        for y in (.11,1.25):
            body_parts.append(box("DoorHandle",(s*.863,y,.944),(.023,.135,.024),chrome,.006))
        body_parts.append(box("FrontIndicator",(s*.793,-2.265,.714),
                              (.115,.060,.043),amber,.014))
    join(body_parts,"Body")
    for i,(y,s) in enumerate((y,s) for y in (-1.397,1.397) for s in (-1,1)):
        join([
            disc("Tyre",(s*.771,y,.342),.342,.204,rubber,(0,math.pi/2,0)),
            disc("BrightRim",(s*.876,y,.342),.245,.010,chrome,(0,math.pi/2,0)),
            disc("WheelInset",(s*.882,y,.342),.211,.008,dark,(0,math.pi/2,0)),
            disc("Hubcap",(s*.887,y,.342),.132,.004,chrome,(0,math.pi/2,0)),
        ],"Wheel"+str(i+1))
    bumpers = []
    for s in (-1,1):
        y = s*2.312
        bumpers.append(box("Bumper",(0,y,.410),(1.66,.100,.095),chrome,.028))
        for x in (-.48,.48):
            bumpers.append(box("Overrider",(x,y,.470),(.068,.100,.242),chrome,.019))
        for x in (-.795,.795):
            bumpers.append(box("BumperReturn",(x,s*2.22,.410),(.07,.22,.095),chrome,.025))
    join(bumpers,"Bumpers")
    # P5B lamps: large upper main lamp, smaller lower round lamp on each side.
    for i,(x,z,r) in enumerate([
        (-.665,.819,.133),(-.665,.544,.095),
        (.665,.819,.133),(.665,.544,.095),
    ]):
        join([
            disc("LampRim",(x,-2.291,z),r,.047,chrome,(math.pi/2,0,0)),
            disc("LampLens",(x,-2.319,z),r*.82,.015,lamp,(math.pi/2,0,0)),
        ],"Headlamp"+str(i+1))
    # Broad vertical-slatted grille with a substantial central chrome division.
    grille = [
        box("GrilleSurround",(0,-2.295,.724),(1.003,.045,.495),chrome,.048),
        box("GrilleInset",(0,-2.322,.724),(.931,.014,.430),dark,.028),
    ]
    for i in range(-13,14):
        grille.append(box("GrilleBar",(i*.032,-2.334,.724),
                          (.009,.010,.412),chrome,.002))
    grille.append(box("GrilleCentre",(0,-2.341,.724),(.039,.012,.434),chrome,.003))
    join(grille,"Grille")
    tails = []
    for s in (-1,1):
        tails.extend([
            box("TailHousing",(s*.750,2.287,.747),(.105,.046,.270),chrome,.019),
            box("TailRed",(s*.750,2.316,.716),(.075,.015,.154),tail,.009),
            box("TailAmber",(s*.750,2.316,.828),(.075,.015,.060),amber,.008),
        ])
    join(tails,"Taillamps")
    join([
        box("FrontPlate",(0,-2.346,.368),(.438,.018,.133),dark,.006),
        box("RearPlate",(0,2.321,.667),(.310,.020,.195),dark,.008),
    ],"Plates")
    for o in bpy.context.scene.objects:
        normals(o)
    bpy.context.scene.unit_settings.scale_length = 1
    print("P5B_BASE",len(bpy.context.scene.objects))


def interp(y):
    for a,b in zip(CABIN,CABIN[1:]):
        if a[0]-.00001 <= y <= b[0]+.00001:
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
    """Independent pane islands projected 16 mm outside the supporting surface."""
    glass = bpy.data.materials[P+"Glass"]
    chrome = bpy.data.materials[P+"Chrome"]
    panels = []
    def panel(name,points):
        c = sum((Vector(p) for p in points),Vector())/len(points)
        inner = [c+(Vector(p)-c)*.961 for p in points]
        n = len(points)
        panels.append(mesh(name+"Trim",points+[tuple(p) for p in inner],
            [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],chrome))
        panels.append(mesh(name,[tuple(p) for p in inner],[tuple(range(n))],glass))
    panel("Windscreen",[
        (-.719,-.974,upper(-.974,-.719)),(0,-.986,upper(-.986,0)),
        (.719,-.974,upper(-.974,.719)),(.656,-.682,upper(-.682,.656)),
        (0,-.669,upper(-.669,0)),(-.656,-.682,upper(-.682,-.656)),
    ])
    for s in (-1,1):
        def points(yzs):
            return [(s*side(y,z),y,z) for y,z in yzs]
        panel("FrontQuarter",points([(-.907,1.044),(-.653,1.353),(-.570,1.365),(-.570,1.044)]))
        panel("FrontDoor",points([(-.536,1.044),(-.536,1.371),(-.44,1.386),
                                  (.205,1.398),(.205,1.044)]))
        panel("RearDoor",points([(.267,1.044),(.267,1.398),(.903,1.388),
                                 (1.051,1.359),(1.288,1.120),(1.288,1.044)]))
    panel("RearWindow",[
        (-.655,1.155,upper(1.155,-.655)),(0,1.145,upper(1.145,0)),
        (.655,1.155,upper(1.155,.655)),(.710,1.461,upper(1.461,.710)),
        (0,1.474,upper(1.474,0)),(-.710,1.461,upper(1.461,-.710)),
    ])
    o = join(panels,"Glazing")
    # Subdivision before projection prevents a large pane from crossing a loft.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=5,use_grid_fill=True)
    bm.to_mesh(o.data)
    bm.free()
    body = bpy.data.objects[P+"Body"]
    tree = BVHTree.FromPolygons([body.matrix_world @ v.co for v in body.data.vertices],
        [list(p.vertices) for p in body.data.polygons])
    inv = o.matrix_world.inverted()
    for v in o.data.vertices:
        near,n,idx,d = tree.find_nearest(o.matrix_world @ v.co)
        v.co = inv @ (near+n*.016)
    o.data.update()
    distances = []
    for v in o.data.vertices:
        q = o.matrix_world @ v.co
        near,n,idx,d = tree.find_nearest(q)
        distances.append((q-near).dot(n))
    print("P5B_GLAZING_CLEARANCE",min(distances),max(distances))


def export_check(filepath):
    primitives.P = P
    return primitives.export_check(filepath)
