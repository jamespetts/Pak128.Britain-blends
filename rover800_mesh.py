"""Photo-referenced Rover 800 saloon mesh, executed in the live Blender 4.5 editor."""
import bpy
import math
from mathutils import Vector


class Parts:
    def __init__(self):
        self.v, self.f, self.mi = [], [], []

    def face(self, points, material):
        n = len(self.v)
        self.v.extend(points)
        self.f.append(tuple(range(n, len(self.v))))
        self.mi.append(material)

    def box(self, lo, hi, material):
        x, y, z = lo
        X, Y, Z = hi
        p = [(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),
             (x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
        for ids in [(0,3,2,1),(4,5,6,7),(0,1,5,4),
                    (1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.face([p[i] for i in ids], material)

    def panel(self, points, material, offset=0.0):
        p = [Vector(v) for v in points]
        normal = (p[1]-p[0]).cross(p[2]-p[0]).normalized()
        self.face([tuple(v+normal*offset) for v in p], material)

    def strip(self, points, radius, material):
        for a, b in zip(points, points[1:]):
            a, b = Vector(a), Vector(b)
            d = (b-a).normalized()
            e = d.cross(Vector((0,0,1)))
            if e.length < .01:
                e = d.cross(Vector((0,1,0)))
            e.normalize()
            t = d.cross(e).normalized()
            rings = [[tuple(c+radius*(math.cos(i*math.pi/2)*e+
                       math.sin(i*math.pi/2)*t)) for i in range(4)] for c in [a,b]]
            for i in range(4):
                j = (i+1)%4
                self.face([rings[0][i],rings[0][j],rings[1][j],rings[1][i]],material)

    def object(self, name):
        mesh = bpy.data.meshes.new(name+"Mesh")
        mesh.from_pydata(self.v, [], self.f)
        mesh.materials.clear()
        for mat in MATERIALS:
            mesh.materials.append(mat)
        for poly, mi in zip(mesh.polygons, self.mi):
            poly.material_index = mi
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


def material(name, rgb, metallic=0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*rgb, 1)
    n.inputs["Metallic"].default_value = metallic
    n.inputs["Roughness"].default_value = .36
    m.diffuse_color = (*rgb,1)
    return m


def build_body():
    p = Parts()
    sections = [(-2.32,.77,.735),(-2.10,.84,.80),(-1.38,.865,.87),
                (-.88,.855,.94),(.4,.865,.965),(1.60,.85,.965),
                (2.13,.82,.91),(2.32,.77,.855)]
    def interp(y):
        for (a,w,z),(b,W,Z) in zip(sections,sections[1:]):
            if a <= y <= b:
                t=(y-a)/(b-a)
                return w+t*(W-w),z+t*(Z-z)
        return sections[-1][1:]
    ys=sorted(set([s[0] for s in sections]+
        [c+.35*math.cos(i*math.pi/12) for c in [-1.38,1.38] for i in range(13)]))
    for a,b in zip(ys,ys[1:]):
        wa,za=interp(a)
        wb,zb=interp(b)
        def bottom(y):
            return max([.25]+[.32+math.sqrt(max(0,.35**2-(y-c)**2))
                              for c in [-1.38,1.38] if abs(y-c)<=.35001])
        for s in [-1,1]:
            p.face([(s*wa,a,za),(s*wb,b,zb),
                    (s*(wb-.025),b,bottom(b)),(s*(wa-.025),a,bottom(a))],0)
        p.face([(-wa,a,za),(wa,a,za),(wb,b,zb),(-wb,b,zb)],0)
    for y,w,z in [sections[0],sections[-1]]:
        p.face([(-w,y,.25),(w,y,.25),(w,y,z),(-w,y,z)],0)
    # Cabin surfaces: glazing is deliberately added only after all other parts.
    front=[(-.80,-.88,.94),(.80,-.88,.94),(.675,-.23,1.385),(-.675,-.23,1.385)]
    rear=[(.79,1.60,.965),(-.79,1.60,.965),(-.675,.91,1.385),(.675,.91,1.385)]
    p.face(front,0)
    p.face(rear,0)
    p.face([(-.675,-.23,1.385),(.675,-.23,1.385),
            (.675,.91,1.385),(0,.97,1.4),(-.675,.91,1.385)],0)
    for s in [-1,1]:
        p.face([(s*.80,-.88,.94),(s*.675,-.23,1.385),
                (s*.675,.91,1.385),(s*.79,1.60,.965)],0)
        # Straight shoulder strips and rub strips.
        p.strip([(s*.858,-1.02,.925),(s*.868,.42,.95),(s*.85,1.68,.94)],.009,3)
        p.strip([(s*.865,-1.04,.58),(s*.87,.1,.60),(s*.862,.98,.61)],.018,2)
        for y in [-.24,.91]:
            p.box((min(s*.866,s*.875),y,.81),(max(s*.866,s*.875),y+.15,.835),3)
    p.object("Rover800Body")


def build_wheels():
    for s in [-1,1]:
        for y in [-1.38,1.38]:
            p=Parts()
            rings=[(s*.70,.285),(s*.855,.315),(s*.88,.28),(s*.884,.205)]
            for (x,r),(X,R) in zip(rings,rings[1:]):
                for i in range(16):
                    a=i*2*math.pi/16
                    b=(i+1)*2*math.pi/16
                    p.face([(x,y+math.cos(a)*r,.315+math.sin(a)*r),
                            (x,y+math.cos(b)*r,.315+math.sin(b)*r),
                            (X,y+math.cos(b)*R,.315+math.sin(b)*R),
                            (X,y+math.cos(a)*R,.315+math.sin(a)*R)],2)
            p.face([(s*.886,y+math.cos(i*2*math.pi/16)*.205,
                     .315+math.sin(i*2*math.pi/16)*.205) for i in range(16)],4)
            p.object("Rover800Wheel"+str(s)+"_"+str(y))


def build_details():
    p=Parts()
    for y in [-2.345,2.345]:
        p.box((-.80,y-.0 if y<0 else y-.09,.30),
              (.80,y+.09 if y<0 else y,.54),0)
        p.box((-.80,y-.003 if y<0 else y-.022,.51),
              (.80,y+.022 if y<0 else y+.003,.54),3)
    p.object("Rover800Bumpers")
    p=Parts()
    for s in [-1,1]:
        pts=[(s*.31,-2.343,.565),(s*.765,-2.343,.565),
             (s*.744,-2.343,.735),(s*.31,-2.343,.755)]
        p.face(pts,5)
        p.strip(pts+[pts[0]],.011,3)
    p.object("Rover800Headlamps")
    p=Parts()
    for s in [-1,1]:
        p.box((min(s*.27,s*.77),2.323,.58),(max(s*.27,s*.77),2.339,.79),6)
        p.box((min(s*.81,s*.827),1.97,.61),(max(s*.81,s*.827),2.30,.78),6)
    p.object("Rover800Taillamps")
    p=Parts()
    outline=[(-.285,-2.342,.565),(.285,-2.342,.565),
             (.27,-2.302,.755),(-.27,-2.302,.755)]
    p.face(outline,2)
    p.strip(outline+[outline[0]],.016,3)
    for x in [-.22,-.16,-.10,-.04,.04,.10,.16,.22]:
        p.strip([(x,-2.349,.59),(x,-2.316,.73)],.005,3)
    p.strip([(0,-2.352,.58),(0,-2.316,.75)],.009,3)
    # Rover shield, high contrast dark field with gold edge.
    shield=[(-.041,-2.337,.744),(.041,-2.337,.744),
            (.030,-2.352,.666),(0,-2.355,.642),(-.030,-2.352,.666)]
    p.face(shield,2)
    p.strip(shield+[shield[0]],.006,7)
    p.face([(-.022,-2.359,.716),(.022,-2.359,.716),(0,-2.363,.669)],7)
    p.object("Rover800Grille")
    p=Parts()
    p.box((-.255,-2.350,.365),(.255,-2.34,.475),5)
    p.box((-.255,2.342,.365),(.255,2.350,.475),8)
    p.object("Rover800Plates")
    p=Parts()
    for s in [-1,1]:
        p.box((min(s*.76,s*.89),-.67,.97),(max(s*.76,s*.89),-.43,1.075),0)
        p.box((min(s*.78,s*.88),-.426,.985),(max(s*.78,s*.88),-.42,1.06),4)
    p.object("Rover800Mirrors")


def build_glazing():
    p=Parts()
    # Every polygon is shifted 15 mm along the outward surface normal.
    front=[(-.752,-.830,.974),(.752,-.830,.974),
           (.633,-.253,1.369),(-.633,-.253,1.369)]
    rear=[(.746,1.544,.999),(-.746,1.544,.999),
          (-.631,.938,1.368),(.631,.938,1.368)]
    panels=[front,rear]
    def side_x(z):
        return .80-(z-.94)*(.125/.445)
    for s in [-1,1]:
        outlines=[
            [(-.787,.978),(-.256,1.345),(.245,1.345),(.245,.978)],
            [(.327,.978),(.327,1.345),(.875,1.345),(1.005,1.267),(1.005,.978)],
            [(1.065,.978),(1.065,1.229),(1.478,.978)]]
        for outline in outlines:
            pts=[(s*side_x(z),y,z) for y,z in outline]
            if s<0:
                pts.reverse()
            # Ensure side normals face away from the car centre.
            a,b,c=map(Vector,pts[:3])
            if (b-a).cross(c-a).x*s<0:
                pts.reverse()
            panels.append(pts)
    for pts in panels:
        p.panel(pts,1,.015)
        vs=list(map(Vector,pts))
        normal=(vs[1]-vs[0]).cross(vs[2]-vs[0]).normalized()
        trim=[tuple(v+normal*.018) for v in vs]
        p.strip(trim+[trim[0]],.009,3)
    obj=p.object("Rover800Glazing")
    obj["exterior_offset_m"]=.015
    obj["individual_window_panels"]=8


def build():
    global MATERIALS
    MATERIALS=[
        material("Rover800Paint",(.52,.09,.09),.12),
        material("Rover800Glass",(.075,.145,.19),.25),
        material("Rover800Rubber",(.022,.025,.028)),
        material("Rover800Chrome",(.65,.69,.71),.75),
        material("Rover800Alloy",(.40,.43,.46),.6),
        material("Rover800Lamp",(.80,.86,.85),.15),
        material("Rover800RedLamp",(.55,.018,.025)),
        material("Rover800Badge",(.75,.57,.22),.5),
        material("Rover800RearPlate",(.83,.65,.12))]
    build_body()
    build_wheels()
    build_details()
    build_glazing()
    bpy.context.view_layer.update()
