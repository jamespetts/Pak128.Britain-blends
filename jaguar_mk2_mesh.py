"""Fixed Jaguar Mk2 geometry referenced to the supplied Mk2 photographs.

Front is -Y; master dimensions are metres. Glazing is built after body details.
"""
import bpy
import bmesh
import math
import rover_p4_75_mesh as primitives
from mathutils import Vector
from mathutils.bvhtree import BVHTree

P = "JaguarMk2"
primitives.P = P
material = primitives.material
mesh = primitives.mesh
box = primitives.box
disc = primitives.disc
loft = primitives.loft
join = primitives.join
normals = primitives.normals

# Photo estimates: bonnet ~34% of length, glazed cabin ~43%; roof crown is
# slightly forward of cabin centre. The measured wheelbase calibrates scale.
CABIN = [
    (-.83,.790,.90,.950,.754,.998),
    (-.41,.790,.90,.950,.659,1.365),
    (-.20,.790,.90,.950,.655,1.431),
    (.05,.790,.90,.950,.655,1.448),
    (.53,.790,.90,.950,.655,1.437),
    (.80,.790,.90,.950,.664,1.375),
    (1.03,.786,.90,.950,.698,1.185),
    (1.31,.778,.90,.950,.745,1.001),
]


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    primitives.P = P
    paint = material("Paint",(.07,.17,.10))
    chrome = material("Chrome",(.68,.72,.74),.70)
    dark = material("Dark",(.012,.017,.020))
    rubber = material("Rubber",(.023,.025,.028))
    lamp = material("Lamp",(.91,.93,.86))
    tail = material("Tail",(.62,.018,.013))
    amber = material("Amber",(.86,.23,.015))
    badge = material("Badge",(.58,.035,.025))
    material("Glass",(.12,.23,.30))
    lower = loft("Body",[
        (-2.235,.713,.34,.780,.455,.941),
        (-2.08,.815,.30,.837,.535,.970),
        (-1.72,.8445,.28,.866,.602,.982),
        (-1.405,.8445,.28,.879,.640,.989),
        (-.83,.824,.28,.886,.763,.992),
        (-.30,.817,.28,.887,.772,.989),
        (.50,.820,.28,.885,.771,.986),
        (1.03,.838,.28,.883,.759,.986),
        (1.326,.8445,.28,.871,.727,.977),
        (1.64,.836,.29,.835,.658,.932),
        (2.02,.785,.32,.748,.549,.824),
        (2.235,.718,.36,.637,.422,.702),
    ],paint)
    # Shallow arch cuts leave the tyre volume intersecting the inner wings.
    for y in (-1.405,1.326):
        for s in (-1,1):
            cut = disc("ArchCut",(s*.878,y,.335),.364,.24,dark,(0,math.pi/2,0))
            bpy.context.view_layer.objects.active = lower
            mod = lower.modifiers.new("WheelArch",'BOOLEAN')
            mod.object = cut
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cut,do_unlink=True)
    parts = [lower,loft("Cabin",CABIN,paint)]
    # Chrome waist strip follows the shoulder; narrow door divisions.
    for s in (-1,1):
        verts = [(s*x,y,z) for y,x,z in [
            (-1.97,.811,.855),(-.84,.830,.910),(.50,.826,.909),
            (1.32,.843,.886),(2.05,.780,.756)]]
        for a,b in zip(verts,verts[1:]):
            d = Vector(b)-Vector(a)
            strip = box("Waist",(Vector(a)+Vector(b))/2,(.012,d.length,.014),chrome,.003)
            strip.rotation_euler = d.to_track_quat('Y','Z').to_euler()
            parts.append(strip)
        for y in (-.74,.24,1.17):
            parts.append(box("DoorSeam",(s*.820,y,.568),(.008,.008,.535),dark))
        for y in (.12,1.04):
            parts.append(box("Handle",(s*.833,y,.897),(.022,.135,.022),chrome,.006))
        # Small raised rear wing edges, not tall fins.
        parts.append(mesh("RearWingEdge",
            [(s*.764,1.57,.901),(s*.737,2.17,.795),
             (s*.695,2.22,.681),(s*.695,1.59,.875)],
            [(0,1,2,3)],paint))
    body = join(parts,"Body")
    for i,(y,s) in enumerate((y,s) for y in (-1.405,1.326) for s in (-1,1)):
        tyre = disc("Tyre",(s*.730,y,.335),.335,.20,rubber,(0,math.pi/2,0))
        rim = disc("Rim",(s*.833,y,.335),.239,.010,chrome,(0,math.pi/2,0))
        inset = disc("WheelInset",(s*.839,y,.335),.207,.008,dark,(0,math.pi/2,0))
        cap = disc("Hubcap",(s*.841,y,.335),.143,.007,chrome,(0,math.pi/2,0))
        join([tyre,rim,inset,cap],"Wheel"+str(i+1))
    bumpers = []
    for s in (-1,1):
        y = s*2.245
        bumpers.append(box("Bumper",(0,y,.408),(1.53,.10,.090),chrome,.032))
        for x in (-.50,.50):
            bumpers.append(box("Overrider",(x,y,.471),(.068,.100,.242),chrome,.022))
        for x in (-.744,.744):
            bumpers.append(box("BumperReturn",(x,s*2.135,.408),(.068,.25,.090),chrome,.025))
    join(bumpers,"Bumpers")
    # Four individual units: larger outer main lamps and smaller inner lamps.
    for i,(x,z,r) in enumerate([(-.590,.778,.126),(-.344,.569,.089),
                                (.344,.569,.089),(.590,.778,.126)]):
        join([disc("LampRim",(x,-2.239,z),r,.040,chrome,(math.pi/2,0,0)),
              disc("LampLens",(x,-2.264,z),r*.82,.015,lamp,(math.pi/2,0,0))],
             "Headlamp"+str(i+1))
    # Oval vertical grille, including the red/gold circular Jaguar badge.
    verts = [(0,-2.257,.674)]
    for i in range(40):
        a = i*2*math.pi/40
        verts.append((.218*math.sin(a),-2.257,.674+.278*math.cos(a)))
    grille = [mesh("GrilleInset",verts,[(0,i+1,(i+1)%40+1) for i in range(40)],dark)]
    ringverts = []
    for rx,rz in ((.231,.290),(.215,.274)):
        ringverts.extend([(rx*math.sin(i*2*math.pi/40),-2.271,
                           .674+rz*math.cos(i*2*math.pi/40)) for i in range(40)])
    grille.append(mesh("GrilleSurround",ringverts,
        [(i,(i+1)%40,(i+1)%40+40,i+40) for i in range(40)],chrome))
    for i in range(-6,7):
        x = i*.030
        height = .535*math.sqrt(1-(x/.218)**2)
        grille.append(box("VerticalBar",(x,-2.269,.674),(.009,.010,height),chrome,.002))
    grille.extend([disc("BadgeRim",(0,-2.275,.947),.039,.014,chrome,(math.pi/2,0,0)),
                   disc("Badge",(0,-2.285,.947),.027,.010,badge,(math.pi/2,0,0))])
    join(grille,"Grille")
    tails = []
    for s in (-1,1):
        x = s*.690
        tails.append(box("TailHousing",(x,2.161,.679),(.112,.10,.247),chrome,.033))
        tails.append(box("TailRed",(x,2.219,.707),(.080,.024,.131),tail,.028))
        tails.append(box("TailAmber",(x,2.223,.763),(.080,.023,.056),amber,.015))
        tails.append(disc("RoundTailRim",(x,2.227,.577),.039,.025,chrome,(math.pi/2,0,0)))
        tails.append(disc("RoundTailLens",(x,2.244,.577),.029,.012,tail,(math.pi/2,0,0)))
    join(tails,"Taillamps")
    join([box("FrontPlate",(0,-2.282,.355),(.43,.020,.137),dark,.006),
          box("RearPlate",(0,2.225,.656),(.295,.025,.225),dark,.010)],"Plates")
    for o in bpy.context.scene.objects:
        normals(o)
    bpy.context.scene.unit_settings.scale_length = 1
    print("JAGUAR_BASE",len(bpy.context.scene.objects))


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
    """Independent panels projected 16 mm beyond the supporting body surface."""
    glass = bpy.data.materials[P+"Glass"]
    chrome = bpy.data.materials[P+"Chrome"]
    panels = []
    def panel(name,points):
        c = sum((Vector(p) for p in points),Vector())/len(points)
        inner = [c+(Vector(p)-c)*.962 for p in points]
        n = len(points)
        panels.append(mesh(name+"Trim",points+[tuple(p) for p in inner],
            [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],chrome))
        panels.append(mesh(name,[tuple(p) for p in inner],[tuple(range(n))],glass))
    panel("Windscreen",[
        (-.670,-.788,upper(-.788,-.670)),(0,-.800,upper(-.800,0)),
        (.670,-.788,upper(-.788,.670)),(.601,-.419,upper(-.419,.601)),
        (0,-.392,upper(-.392,0)),(-.601,-.419,upper(-.419,-.601))])
    for s in (-1,1):
        def points(yzs):
            return [(s*side(y,z),y,z) for y,z in yzs]
        panel("FrontQuarter",points([(-.737,.994),(-.420,1.303),(-.381,.994)]))
        panel("FrontDoor",points([(-.347,.994),(-.389,1.309),(-.188,1.366),
                                  (.185,1.381),(.185,.994)]))
        panel("RearDoor",points([(.235,.994),(.235,1.381),(.518,1.365),
                                 (.727,1.319),(.757,.994)]))
        panel("RearQuarter",points([(.795,.994),(.771,1.298),(.914,1.189),
                                    (1.126,1.039),(1.105,.994)]))
    panel("RearWindow",[
        (-.592,.835,upper(.835,-.592)),(0,.828,upper(.828,0)),
        (.592,.835,upper(.835,.592)),(.651,1.249,upper(1.249,.651)),
        (0,1.270,upper(1.270,0)),(-.651,1.249,upper(1.249,-.651))])
    o = join(panels,"Glazing")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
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
    print("JAGUAR_GLAZING_CLEARANCE",min(distances),max(distances))


def export_check(filepath):
    primitives.P = P
    return primitives.export_check(filepath)
