"""Fixed low-poly F01 geometry, photograph-referenced; run in live Blender 4.5."""
import bpy
import math
from mathutils import Vector

P = "BMW7F01"


def material(name, rgb, metallic=0.0, roughness=0.4):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*rgb, 1)
    n.inputs["Metallic"].default_value = metallic
    n.inputs["Roughness"].default_value = roughness
    m.diffuse_color = (*rgb, 1)
    return m


class Mesh:
    def __init__(self, name, mats):
        self.name, self.mats = P + name, mats
        self.v, self.f, self.mi = [], [], []

    def face(self, points, mat=0):
        i = len(self.v)
        self.v.extend(points)
        self.f.append(tuple(range(i, len(self.v))))
        self.mi.append(mat)

    def box(self, c, size, mat=0):
        x, y, z = c
        a, b, d = [s / 2 for s in size]
        v = [(x+i*a, y+j*b, z+k*d) for i,j,k in
             [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
              (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.face([v[i] for i in f], mat)

    def cylinder(self, x1, x2, y, z, radius, mat=0, count=20):
        rings = [[(x, y+radius*math.sin(i*2*math.pi/count),
                   z+radius*math.cos(i*2*math.pi/count)) for i in range(count)]
                 for x in [x1, x2]]
        self.face(rings[0][::-1], mat)
        self.face(rings[1], mat)
        for i in range(count):
            j = (i+1) % count
            self.face([rings[0][i],rings[0][j],rings[1][j],rings[1][i]], mat)

    def finish(self):
        data = bpy.data.meshes.new(self.name)
        data.from_pydata(self.v, [], self.f)
        data.update()
        o = bpy.data.objects.new(self.name, data)
        bpy.context.collection.objects.link(o)
        for m in self.mats:
            data.materials.append(m)
        for p, mi in zip(data.polygons, self.mi):
            p.material_index = mi
        return o


def build():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint = material(P+"Paint", (0.30,0.34,0.40), .45, .28)
    glass = material(P+"Glass", (.045,.10,.145), .25, .22)
    rubber = material(P+"Rubber", (.018,.022,.027))
    chrome = material(P+"Chrome", (.62,.66,.69), .7, .22)
    dark = material(P+"Dark", (.008,.012,.017))
    head = material(P+"Headlamp", (.80,.88,.94), .2)
    red = material(P+"Taillamp", (.60,.012,.023))
    white = material(P+"PlateWhite", (.88,.89,.85))
    yellow = material(P+"PlateYellow", (.90,.65,.06))
    body = Mesh("Body", [paint,chrome,dark])
    ys = sorted(set([-2.536,-2.40,-2.1,-1.96,-1.88,-1.74,-1.57,-1.40,
                     -1.23,-1.18,-1.10,-.8,0,.7,1.10,1.16,1.30,1.50,
                     1.70,1.84,1.90,2.15,2.40,2.536]))
    rings = []
    for y in ys:
        end = max(0, (abs(y)-2.12)/.416)
        w = .951-.105*end
        hood = .99 if y < -1.1 else 1.015
        if y < -2.1:
            hood = .99-.09*((-y-2.1)/.436)
        if y > 1.6:
            hood = 1.015-.055*((y-1.6)/.936)
        arch = .22
        for wy in [-1.57,1.50]:
            d = abs(y-wy)
            if d < .39:
                arch = max(arch, .35+math.sqrt(.39**2-d**2))
        loww = w*(.98-.10*end)
        arch = max(arch,.22+.06*end)
        shoulder = min(.94,hood-.005)
        side = min(.84,hood-.04)
        ring = [(-.60,y,.19),(-loww,y,arch),(-w,y,side),
                (-w*.985,y,shoulder),(-w*.84,y,hood),
                (0,y,hood+.018),(w*.84,y,hood),(w*.985,y,shoulder),
                (w,y,side),(loww,y,arch),(.60,y,.19)]
        rings.append(ring)
    for a,b in zip(rings,rings[1:]):
        for i in range(len(a)):
            j = (i+1)%len(a)
            body.face([a[i],a[j],b[j],b[i]])
    body.face(rings[0][::-1])
    body.face(rings[-1])
    roof = [(-1.12,.84,1.025),(-.43,.70,1.447),(.20,.71,1.479),
            (.76,.70,1.435),(1.63,.84,1.035)]
    cr = []
    for y,w,z in roof:
        cr.append([(-.87,y,1.015),(-w,y,z),(0,y,z),(w,y,z),(.87,y,1.015)])
    for a,b in zip(cr,cr[1:]):
        for i in range(4):
            body.face([a[i],a[i+1],b[i+1],b[i]])
    # Narrow shoulder moulding and visible four-door handles.
    for s in [-1,1]:
        body.box((s*.944,.25,.903),(.012,3.28,.018))
        for y in [-.12,.98]:
            body.box((s*.914,y,.974),(.024,.19,.025),1)
        body.box((s*.931,.20,.278),(.016,2.85,.021),1)
    body.finish()
    for s in [-1,1]:
        for index,y in enumerate([-1.57,1.50]):
            wheel = Mesh("Wheel"+("L" if s < 0 else "R")+str(index),
                         [rubber,chrome,dark])
            wheel.cylinder(s*.735,s*.935,y,.35,.35)
            wheel.cylinder(s*.938,s*.942,y,.35,.265,2)
            # Ten broad spokes remain legible in intermediate previews.
            for i in range(10):
                a = i*2*math.pi/10
                points = []
                for r,t in [(.075,a-.27),(.255,a-.075),(.255,a+.075),(.075,a+.27)]:
                    points.append((s*.944,y+r*math.sin(t),.35+r*math.cos(t)))
                wheel.face(points,1)
            wheel.cylinder(s*.945,s*.948,y,.35,.073,1)
            wheel.finish()
    bump = Mesh("Bumpers",[paint,dark,chrome])
    bump.box((0,-2.479,.40),(1.61,.09,.26))
    bump.box((0,-2.529,.36),(1.40,.012,.105),1)
    bump.box((0,-2.530,.293),(1.52,.012,.021),2)
    bump.box((0,2.485,.40),(1.62,.075,.25))
    bump.box((0,2.527,.285),(1.32,.012,.024),2)
    bump.finish()
    lamps = Mesh("Headlamps",[head,dark])
    for s in [-1,1]:
        lamps.face([(s*.48,-2.563,.69),(s*.80,-2.563,.70),
                    (s*.85,-2.563,.845),(s*.51,-2.563,.835)])
        lamps.face([(s*.80,-2.563,.70),(s*.85,-2.563,.845),
                    (s*.921,-2.25,.845),(s*.931,-2.25,.78)])
    lamps.finish()
    tails = Mesh("Taillamps",[red,chrome])
    for s in [-1,1]:
        # Connected front-facing inner arm and tall outer arm make an L.
        tails.face([(s*.40,2.56,.75),(s*.65,2.56,.75),
                    (s*.65,2.56,.66),(s*.84,2.56,.66),
                    (s*.84,2.56,.88),(s*.40,2.56,.88)])
        tails.face([(s*.84,2.56,.88),(s*.963,2.13,.91),
                    (s*.963,2.15,.79),(s*.84,2.56,.66)])
    tails.box((0,2.568,.855),(1.47,.012,.028),1)
    tails.finish()
    grille = Mesh("Grille",[chrome,dark])
    for s in [-1,1]:
        outer=[(s*.027,-2.546,.645),(s*.38,-2.546,.645),
               (s*.435,-2.520,.705),(s*.43,-2.522,.875),
               (s*.06,-2.546,.89)]
        grille.face(outer)
        centre=sum((Vector(v) for v in outer),Vector())/len(outer)
        inner=[tuple(centre+(Vector(v)-centre)*.88+Vector((0,-.004,0))) for v in outer]
        grille.face(inner,1)
        for i in range(1,8):
            grille.box((s*(.055+i*.043),-2.553,.773),(.012,.008,.182))
    grille.finish()
    plates=Mesh("Plates",[white,yellow,dark])
    plates.box((0,-2.543,.515),(.47,.01,.105),0)
    plates.box((0,2.547,.702),(.47,.01,.105),1)
    plates.finish()
    mirrors=Mesh("Mirrors",[paint,dark])
    for s in [-1,1]:
        mirrors.box((s*.911,-.88,1.055),(.055,.15,.053),1)
        mirrors.box((s*.915,-.90,1.115),(.072,.22,.105))
    mirrors.finish()
    # Glazing is built LAST: disconnected panels, outside the cabin surfaces.
    glazing=Mesh("Glazing",[glass,chrome,dark])
    def top(y):
        for (a,w,z),(b,v,h) in zip(roof,roof[1:]):
            if a <= y <= b:
                t=(y-a)/(b-a)
                return w+(v-w)*t,z+(h-z)*t
        raise ValueError(y)
    for s in [-1,1]:
        panels = [[(-1.015,1.06),(-.39,1.405),(.10,1.431),(.10,1.06)],
                  [(.235,1.06),(.235,1.430),(.71,1.394),(1.00,1.251),(1.00,1.06)],
                  [(1.045,1.06),(1.045,1.222),(1.47,1.075),(1.43,1.06)]]
        for panel in panels:
            points=[]
            for y,z in panel:
                w,h=top(y)
                x=.87+(w-.87)*(z-1.015)/(h-1.015)
                points.append((s*(x+.015),y,z))
            glazing.face(points)
    for lower,upper,sign in [(-1.057,-.49,-1),(1.56,.825,1)]:
        points=[]
        for y,s in [(lower,-1),(lower,1),(upper,1),(upper,-1)]:
            w,z=top(y)
            points.append((s*w*.945,y+sign*.008,z+.012))
        glazing.face(points)
    glazing.finish()
    bpy.context.scene.unit_settings.scale_length=1
    bpy.context.view_layer.update()
    print("Built",len(bpy.context.scene.objects),"objects")


if __name__ == "__main__":
    build()
