"""Fixed Wolseley 6/80 mesh, measured from the supplied local photographs.

Side photograph: axle spacing approximately 757 / 1184 of projected length;
bonnet to screen base approximately 0.31 length, roof apex approximately 0.60.
Perspective photographs supply the narrow grille, split screen and wing shapes.
"""
import bpy
import bmesh
import math
import rover_p4_75_mesh as primitives
from mathutils import Vector
from mathutils.bvhtree import BVHTree

P = "Wolseley680"
primitives.P = P
material = primitives.material
mesh = primitives.mesh
normals = primitives.normals
loft = primitives.loft
box = primitives.box
disc = primitives.disc


def bounds(o):
    points = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [[round(f(p[i] for p in points), 6) for i in range(3)]
            for f in (min, max)]


def join(objects, name):
    # Every rename prints its world-space bounds, including join's name change.
    before = [(o.name, bounds(o)) for o in objects]
    o = primitives.join(objects, name)
    bpy.context.view_layer.update()
    print("WOLSELEY_JOIN", before, "->", o.name, bounds(o))
    return o


CABIN = [
    (-.90,.750,1.015,1.055,.730,1.105),
    (-.42,.750,1.015,1.055,.660,1.540),
    (-.15,.750,1.015,1.055,.660,1.590),
    (.35,.750,1.015,1.055,.660,1.600),
    (.83,.750,1.015,1.055,.660,1.570),
    (1.10,.750,1.015,1.055,.680,1.465),
    (1.43,.745,1.015,1.050,.715,1.105),
]


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint", (.10,.19,.12))
    chrome = material("Chrome", (.68,.71,.73), .7)
    dark = material("Dark", (.012,.016,.019))
    rubber = material("Rubber", (.022,.024,.027))
    lamp = material("Lamp", (.90,.91,.80))
    tail = material("Tail", (.55,.022,.016))
    material("Glass", (.095,.19,.27))
    badge = material("Badge", (.95,.72,.36))
    body = loft("Body", [
        (-2.20,.49,.32,.89,.31,1.105),
        (-2.02,.535,.29,.985,.40,1.125),
        (-1.55,.58,.29,1.025,.47,1.130),
        (-1.10,.675,.29,1.035,.57,1.130),
        (-.80,.750,.29,1.040,.72,1.130),
        (.20,.750,.29,1.040,.73,1.130),
        (.85,.750,.29,1.040,.73,1.130),
        (1.35,.750,.30,1.025,.71,1.115),
        (1.65,.745,.31,.94,.67,1.035),
        (1.94,.720,.32,.79,.59,.915),
        (2.20,.640,.35,.59,.49,.725),
    ], paint)
    parts = [body, loft("Cabin", CABIN, paint)]
    # Separate rounded wings: the front pair descend into the front doors.
    for s in (-1,1):
        front = loft("FrontWing", [
            (-2.20,.170,.32,.67,.13,.845),
            (-2.08,.225,.29,.81,.16,.975),
            (-1.78,.249,.29,.865,.16,1.035),
            (-1.42,.249,.29,.865,.16,1.045),
            (-1.02,.235,.29,.83,.15,1.005),
            (-.68,.203,.29,.75,.13,.925),
            (-.31,.140,.29,.60,.08,.765),
            (-.10,.055,.29,.39,.025,.465),
        ], paint)
        front.location.x = s*.640
        rear = loft("RearWing", [
            (.64,.050,.30,.48,.025,.58),
            (.84,.145,.29,.71,.09,.86),
            (1.10,.229,.29,.805,.155,.97),
            (1.38,.249,.30,.80,.16,.985),
            (1.70,.239,.31,.74,.15,.91),
            (2.00,.205,.33,.61,.125,.78),
            (2.20,.145,.35,.49,.08,.64),
        ], paint)
        rear.location.x = s*.640
        parts.extend([front,rear])
        for y,wing in ((-1.55,front),(1.244,rear)):
            cut = disc("ArchCut", (s*.875,y,.365), .398,.270,
                       dark,(0,math.pi/2,0))
            bpy.context.view_layer.objects.active = wing
            mod = wing.modifiers.new("WheelArch",'BOOLEAN')
            mod.object = cut
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cut,do_unlink=True)
        parts.append(box("Waist", (s*.758,.25,1.025),
                         (.016,2.10,.022),chrome,.006))
        for y in (-.05,.91):
            parts.append(box("Handle",(s*.766,y,1.035),
                             (.025,.16,.026),chrome,.008))
        # Narrow vertical seams distinguish the two full-height doors.
        for y in (.19,1.10):
            parts.append(box("DoorSeam",(s*.752,y,.67),
                             (.008,.010,.69),dark))
    join(parts,"Body")
    for i,(y,s) in enumerate((y,s) for y in (-1.55,1.244) for s in (-1,1)):
        tyre = disc("Tyre",(s*.750,y,.365),.365,.220,
                    rubber,(0,math.pi/2,0))
        rim = disc("Rim",(s*.862,y,.365),.249,.014,
                   paint,(0,math.pi/2,0))
        cap = disc("Hub",(s*.872,y,.365),.160,.018,
                   chrome,(0,math.pi/2,0))
        join([tyre,rim,cap],"Wheel"+str(i+1))
    bumpers = []
    for y in (-2.198,2.198):
        bumpers.append(box("Bumper",(0,y,.405),(1.64,.10,.105),chrome,.033))
        for x in (-.52,.52):
            bumpers.append(box("Overrider",(x,y,.465),(.065,.095,.25),
                               chrome,.018))
    join(bumpers,"Bumpers")
    heads = []
    for x in (-.642,.642):
        heads.append(disc("HeadRim",(x,-2.161,.790),.145,.09,
                          chrome,(math.pi/2,0,0)))
        heads.append(disc("HeadGlass",(x,-2.212,.790),.120,.016,
                          lamp,(math.pi/2,0,0)))
    join(heads,"Headlamps")
    tails = []
    for x in (-.695,.695):
        tails.append(box("TailRim",(x,2.153,.568),(.102,.065,.18),chrome,.025))
        tails.append(box("TailGlass",(x,2.191,.568),(.070,.018,.132),tail,.018))
    join(tails,"Taillamps")
    # Upright tall grille with an arched top, narrow vertical bars and top badge.
    outline = [(-.26,.420),(-.31,1.035),(-.25,1.095),(0,1.155),
               (.25,1.095),(.31,1.035),(.26,.420),(0,.390)]
    def grille_face(name, scale, y, mat):
        return mesh(name,[(x*scale,y,.76+(z-.76)*scale) for x,z in outline],
                    [tuple(range(len(outline)))],mat)
    grille = [grille_face("GrilleFrame",1,-2.217,chrome),
              grille_face("GrilleDark",.91,-2.229,dark)]
    for i in range(17):
        x = -.247+i*.030875
        top = 1.107-abs(x)*.20
        grille.append(box("GrilleBar",(x,-2.238,(.435+top)/2),
                          (.011,.012,top-.435),chrome))
    grille.append(disc("BadgeRim",(0,-2.240,1.078),.049,.014,
                       chrome,(math.pi/2,0,0)))
    grille.append(disc("IlluminatedBadge",(0,-2.246,1.078),.035,.004,
                       badge,(math.pi/2,0,0)))
    join(grille,"Grille")
    join([box("FrontPlate",(0,-2.232,.307),(.42,.022,.13),dark,.008),
          box("RearPlate",(0,2.105,.715),(.285,.026,.24),dark,.012)],"Plates")
    for o in bpy.context.scene.objects:
        normals(o)
    bpy.context.scene.unit_settings.scale_length = 1
    print("WOLSELEY_BASE",len(bpy.context.scene.objects))


def interp(y):
    for a,b in zip(CABIN,CABIN[1:]):
        if a[0]-.0001 <= y <= b[0]+.0001:
            t = (y-a[0])/(b[0]-a[0])
            return [a[i]+t*(b[i]-a[i]) for i in range(1,6)]
    raise ValueError(y)


def upper(y,x):
    w,b,sh,t,z = interp(y)
    f = abs(x)/t
    drop = .008*f/.78 if f<=.78 else .008+.037*(f-.78)/.22
    return z-drop


def side(y,z):
    w,b,sh,t,zt = interp(y)
    return w+(t-w)*(z-sh)/(zt-.045-sh)


def glazing():
    """Independent window islands, projected 17 mm outside the complete body."""
    glass = bpy.data.materials[P+"Glass"]
    chrome = bpy.data.materials[P+"Chrome"]
    panels = []
    def panel(name,points):
        center = sum((Vector(p) for p in points),Vector())/len(points)
        inner = [center+(Vector(p)-center)*.956 for p in points]
        n = len(points)
        panels.append(mesh(name+"Trim",points+[tuple(p) for p in inner],
                           [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],chrome))
        panels.append(mesh(name,[tuple(p) for p in inner],
                           [tuple(range(n))],glass))
    # The front screen consists of TWO separately bounded, nearly flat panes.
    for s in (-1,1):
        panel("Windscreen",[
            (s*.019,-.835,upper(-.835,s*.019)),
            (s*.634,-.835,upper(-.835,s*.634)),
            (s*.594,-.463,upper(-.463,s*.594)),
            (s*.019,-.463,upper(-.463,s*.019))])
        def points(yzs):
            return [(s*(side(y,z)+.015),y,z) for y,z in yzs]
        panel("FrontSide",points([(-.737,1.142),(-.366,1.485),
                                  (.155,1.510),(.155,1.142)]))
        panel("RearSide",points([(.239,1.142),(.239,1.510),
                                 (.73,1.489),(.73,1.142)]))
        panel("RearQuarter",points([(.773,1.142),(.773,1.476),
                                    (.99,1.395),(1.19,1.142)]))
    panel("RearWindow",[
        (-.51,1.148,upper(1.148,-.51)),
        (.51,1.148,upper(1.148,.51)),
        (.55,1.350,upper(1.350,.55)),
        (-.55,1.350,upper(1.350,-.55))])
    o = join(panels,"Glazing")
    normals(o)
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
    inverse = o.matrix_world.inverted()
    for v in o.data.vertices:
        q = o.matrix_world @ v.co
        near,n,idx,d = tree.find_nearest(q)
        v.co = inverse @ (near+n*.017)
    o.data.update()
    distances = []
    for v in o.data.vertices:
        q = o.matrix_world @ v.co
        near,n,idx,d = tree.find_nearest(q)
        distances.append((q-near).dot(n))
    print("WOLSELEY_GLAZING_CLEARANCE",min(distances),max(distances))


def export_check(filepath):
    primitives.P = P
    return primitives.export_check(filepath)
