"""Fixed BMW E36 four-door mesh, based on e36-a/b reference photographs.

Metres; front -Y. Preview and interchange operations do not open a blend file.
"""
import bpy
import bmesh
import math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import rover_p4_75_mesh as primitives

P = "BMW3E36"
primitives.P = P
material = primitives.material
mesh = primitives.mesh
box = primitives.box
disc = primitives.disc
join = primitives.join
loft = primitives.loft
normals = primitives.normals

# Photo measurements/estimates: bonnet approximately 29% of total length,
# roof approximately 25%, cabin base approximately 53%. Front view e36-a:
# windscreen width about 74% of body width, height about 30% of body height.
# Perspective limits precision; supplied dimensions calibrate the envelope.
CABIN = [
    (-.94,.795,.880,.925,.770,.967),
    (-.30,.795,.880,.925,.638,1.375),
    (-.16,.795,.880,.925,.637,1.393),
    (.67,.795,.880,.925,.637,1.386),
    (.81,.795,.880,.925,.655,1.355),
    (1.44,.795,.880,.925,.765,1.000),
]


def build():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    primitives.P = P
    paint = material("Paint",(.08,.13,.27))
    dark = material("Dark",(.016,.020,.025))
    rubber = material("Rubber",(.025,.027,.030))
    silver = material("Silver",(.58,.62,.65),.65)
    lamp = material("Lamp",(.79,.85,.84))
    tail = material("Tail",(.57,.020,.018))
    amber = material("Amber",(.94,.27,.025))
    white = material("PlateWhite",(.86,.87,.79))
    yellow = material("PlateYellow",(.90,.64,.08))
    material("Glass",(.12,.23,.30))
    lower = loft("Body",[
        (-2.166,.755,.260,.705,.710,.820),
        (-2.04,.818,.210,.755,.770,.850),
        (-1.72,.844,.200,.785,.789,.895),
        (-1.39,.849,.195,.805,.795,.925),
        (-.94,.830,.195,.828,.795,.967),
        (-.20,.827,.195,.833,.795,.977),
        (.72,.830,.195,.839,.795,.987),
        (1.31,.849,.195,.842,.795,1.002),
        (1.64,.841,.200,.840,.789,.997),
        (2.04,.817,.230,.810,.766,.956),
        (2.166,.766,.290,.763,.721,.920),
    ],paint)
    # Cuts remove the outer wing; inner tyres still intersect the body.
    for y in (-1.39,1.31):
        for s in (-1,1):
            cut = disc("ArchCut",(s*.882,y,.300),.328,.285,dark,(0,math.pi/2,0))
            bpy.context.view_layer.objects.active = lower
            mod = lower.modifiers.new("WheelArch","BOOLEAN")
            mod.object = cut
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cut,do_unlink=True)
    parts = [lower,loft("Cabin",CABIN,paint)]
    # Straight shoulder crease and dark mid-body rubbing strips.
    for s in (-1,1):
        for a,b in zip([(-1.99,.824,.767),(-.94,.832,.829),(.72,.833,.840),(1.80,.837,.835)],
                       [(-.94,.832,.829),(.72,.833,.840),(1.80,.837,.835),(2.04,.820,.809)]):
            ya,xa,za = a
            yb,xb,zb = b
            d = Vector((s*(xb-xa),yb-ya,zb-za))
            o = box("Shoulder",(s*(xa+xb)/2,(ya+yb)/2,(za+zb)/2),
                    (.008,d.length,.012),paint)
            o.rotation_euler = d.to_track_quat("Y","Z").to_euler()
            parts.append(o)
        parts.append(box("SideStrip",(s*.839,.06,.635),(.014,2.65,.042),dark,.008))
        for y in (-.82,.22,1.23):
            parts.append(box("DoorSeam",(s*.833,y,.663),(.008,.009,.390),dark))
        for y in (.07,1.08):
            parts.append(box("DoorHandle",(s*.842,y,.848),(.020,.145,.036),dark,.009))
    join(parts,"Body")
    for i,(y,s) in enumerate((y,s) for y in (-1.39,1.31) for s in (-1,1)):
        parts = [
            disc("Tyre",(s*.751,y,.300),.300,.190,rubber,(0,math.pi/2,0)),
            disc("Rim",(s*.850,y,.300),.211,.010,silver,(0,math.pi/2,0)),
            disc("RimInset",(s*.857,y,.300),.170,.006,dark,(0,math.pi/2,0)),
            disc("Hub",(s*.862,y,.300),.080,.008,silver,(0,math.pi/2,0)),
        ]
        for angle in range(0,360,60):
            a = math.radians(angle)
            parts.append(box("Spoke",(s*.862,y+math.sin(a)*.103,.300+math.cos(a)*.103),
                             (.009,.035,.174),silver,.005))
            parts[-1].rotation_euler.x = -a
        join(parts,"Wheel"+str(i+1))
    bumpers = []
    for sy in (-1,1):
        bumpers.extend([
            box("BumperPaint",(0,sy*2.152,.407),(1.61,.128,.236),paint,.036),
            box("BumperRubber",(0,sy*2.207,.490),(1.59,.018,.063),dark,.009),
        ])
        for sx in (-1,1):
            bumpers.append(box("BumperReturn",(sx*.795,sy*2.06,.490),
                               (.032,.255,.063),dark,.008))
    bumpers.append(box("LowerIntake",(0,-2.218,.353),(.94,.012,.081),dark,.010))
    join(bumpers,"Bumpers")
    heads = []
    for s in (-1,1):
        heads.extend([
            box("HeadHousing",(s*.545,-2.159,.721),(.459,.047,.176),dark,.014),
            box("HeadLens",(s*.545,-2.187,.721),(.419,.014,.142),lamp,.009),
            box("Indicator",(s*.782,-2.143,.714),(.072,.033,.157),lamp,.009),
        ])
        # A subtle division suggests the twin reflectors behind rectangular glass.
        heads.append(box("ReflectorSplit",(s*.545,-2.196,.721),(.009,.005,.127),silver))
    join(heads,"Headlamps")
    grille = []
    for s in (-1,1):
        grille.extend([
            box("KidneyRim",(s*.160,-2.172,.712),(.290,.046,.209),silver,.033),
            box("KidneyDark",(s*.160,-2.200,.714),(.248,.016,.169),dark,.025),
        ])
        for j in range(6):
            grille.append(box("KidneySlat",(s*.160+(j-2.5)*.034,-2.212,.714),
                              (.008,.008,.146),silver,.002))
    join(grille,"Grille")
    tails = []
    for s in (-1,1):
        # Rear lamp is taller outboard, with an inward horizontal lower extension.
        pts = [(s*.431,2.184,.691),(s*.776,2.184,.691),
               (s*.776,2.184,.878),(s*.547,2.184,.878),
               (s*.520,2.184,.823),(s*.431,2.184,.823)]
        tails.append(mesh("TailL",pts,[tuple(range(6))],tail))
        tails.append(box("TailAmber",(s*.666,2.195,.851),(.203,.014,.045),amber,.005))
        tails.append(box("TailReverse",(s*.488,2.196,.799),(.092,.012,.039),lamp,.004))
        tails.append(box("TailWrap",(s*.802,2.045,.778),(.025,.220,.150),tail,.013))
    join(tails,"Taillamps")
    join([
        box("FrontPlate",(0,-2.232,.492),(.439,.016,.103),white,.005),
        box("RearPlate",(0,2.183,.752),(.439,.016,.108),yellow,.005),
    ],"Plates")
    mirrors = []
    for s in (-1,1):
        mirrors.extend([
            box("MirrorStem",(s*.803,-.735,1.000),(.094,.067,.043),dark,.012),
            box("MirrorCase",(s*.840,-.749,1.035),(.115,.158,.095),paint,.021),
            box("MirrorGlass",(s*.841,-.664,1.035),(.092,.008,.066),silver,.011),
        ])
    join(mirrors,"Mirrors")
    for o in bpy.context.scene.objects:
        normals(o)
    bpy.context.scene.unit_settings.scale_length = 1
    print("BMW_BASE_OBJECTS",len(bpy.context.scene.objects))


def interp(y):
    for a,b in zip(CABIN,CABIN[1:]):
        if a[0]-.000001 <= y <= b[0]+.000001:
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
    """Build disconnected pane surfaces last, project 15 mm outside body."""
    glass = bpy.data.materials[P+"Glass"]
    dark = bpy.data.materials[P+"Dark"]
    panels = []
    def panel(name,points):
        c = sum((Vector(p) for p in points),Vector())/len(points)
        inner = [c+(Vector(p)-c)*.964 for p in points]
        n = len(points)
        panels.append(mesh(name+"Seal",points+[tuple(p) for p in inner],
                           [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],dark))
        panels.append(mesh(name,[tuple(p) for p in inner],[tuple(range(n))],glass))
    panel("Windscreen",[
        (-.701,-.867,upper(-.867,-.701)),(0,-.883,upper(-.883,0)),
        (.701,-.867,upper(-.867,.701)),(.582,-.343,upper(-.343,.582)),
        (0,-.334,upper(-.334,0)),(-.582,-.343,upper(-.343,-.582)),
    ])
    for s in (-1,1):
        def points(yzs):
            return [(s*side(y,z),y,z) for y,z in yzs]
        panel("FrontDoorGlass",points([
            (-.808,.990),(-.266,1.305),(-.150,1.323),(.208,1.320),(.208,.990)]))
        panel("RearDoorGlass",points([
            (.274,.990),(.274,1.320),(.653,1.314),(.779,1.282),(1.142,1.033),
            (1.081,.990)]))
        panel("RearQuarterGlass",points([
            (1.149,.997),(1.213,1.035),(1.043,1.129),(.856,1.260)]))
    panel("RearWindow",[
        (-.594,.875,upper(.875,-.594)),(0,.860,upper(.860,0)),
        (.594,.875,upper(.875,.594)),(.689,1.377,upper(1.377,.689)),
        (0,1.387,upper(1.387,0)),(-.689,1.377,upper(1.377,-.689)),
    ])
    o = join(panels,"Glazing")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=7,use_grid_fill=True)
    bm.to_mesh(o.data)
    bm.free()
    body = bpy.data.objects[P+"Body"]
    tree = BVHTree.FromPolygons([body.matrix_world @ v.co for v in body.data.vertices],
                              [list(p.vertices) for p in body.data.polygons])
    inv = o.matrix_world.inverted()
    for iteration in range(5):
        for v in o.data.vertices:
            q = o.matrix_world @ v.co
            near,n,idx,d = tree.find_nearest(q)
            signed = (q-near).dot(n)
            if iteration == 0 or signed < .011 or signed > .019:
                v.co = inv @ (near+n*.015)
    o.data.update()
    clearances = []
    for v in o.data.vertices:
        q = o.matrix_world @ v.co
        near,n,idx,d = tree.find_nearest(q)
        clearances.append((q-near).dot(n))
    print("BMW_GLAZING_SIGNED_CLEARANCE",min(clearances),max(clearances))


def export_check(filepath):
    primitives.P = P
    return primitives.export_check(filepath)
