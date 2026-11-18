"""Ford Popular 103E photograph-referenced Stage A geometry, Blender 4.5."""
import bpy
import math
from mathutils import Vector

P = "FordPopular103E"


def material(suffix, colour, metallic=0.0):
    name = P + suffix
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    node = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node.inputs["Base Color"].default_value = (*colour, 1)
    node.inputs["Metallic"].default_value = metallic
    node.inputs["Roughness"].default_value = 0.38
    mat.diffuse_color = (*colour, 1)
    return mat


class Mesh:
    def __init__(self):
        self.v, self.f, self.mi = [], [], []

    def add(self, vertices, faces, mat=0):
        start = len(self.v)
        self.v.extend(vertices)
        self.f.extend(tuple(start + i for i in f) for f in faces)
        self.mi.extend([mat] * len(faces))

    def box(self, centre, size, mat=0):
        x, y, z = centre
        a, b, c = [v / 2 for v in size]
        self.add([(x + i*a, y + j*b, z + k*c)
                  for i,j,k in [(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1),
                                (1,-1,-1),(1,-1,1),(1,1,1),(1,1,-1)]],
                 [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                  (2,3,7,6),(3,0,4,7)], mat)

    def loft(self, rings, mat=0, caps=True):
        n = len(rings[0])
        faces = []
        for j in range(len(rings)-1):
            for i in range(n):
                faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        if caps:
            faces.extend([tuple(reversed(range(n))),
                          tuple((len(rings)-1)*n+i for i in range(n))])
        self.add([v for ring in rings for v in ring], faces, mat)

    def cylinder(self, centre, radius, depth, axis, mat=0, steps=16):
        c = Vector(centre)
        a = Vector(axis).normalized()
        u = a.cross(Vector((0,0,1)))
        if u.length < 0.1:
            u = a.cross(Vector((0,1,0)))
        u.normalize()
        w = a.cross(u)
        rings = []
        for d in [-depth/2, depth/2]:
            rings.append([tuple(c + a*d + radius*(math.cos(t)*u+math.sin(t)*w))
                          for t in [2*math.pi*i/steps for i in range(steps)]])
        self.loft(rings, mat)

    def finish(self, name, materials):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        mesh.materials.clear()
        for mat in materials:
            mesh.materials.append(mat)
        mesh.update()
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(ob)
        for poly, mi in zip(mesh.polygons, self.mi):
            poly.material_index = mi
        # Correct winding without depending on operator enum identifiers.
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        return ob


def build():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint", (0.10,0.19,0.12))
    rubber = material("Rubber", (0.018,0.021,0.023))
    chrome = material("Chrome", (0.57,0.59,0.60), 0.7)
    glass = material("Glass", (0.075,0.14,0.19), 0.15)
    lamp = material("Lamp", (0.84,0.86,0.75))
    red = material("TailRed", (0.52,0.025,0.015))
    dark = material("Dark", (0.012,0.014,0.016))
    rim = material("WheelPaint", (0.33,0.35,0.31))
    mats = [paint,rubber,chrome,glass,lamp,red,dark,rim]
    body = Mesh()
    # Cabin profile measured from pop-b/c: bonnet roughly two fifths of length,
    # upright screen, near-level rounded roof and descending rear body.
    # Constant side-plane x(z) allows separate, genuinely proud window panels.
    def side_x(z):
        return 0.61 - 0.06*(z-1.0)
    stations = [(-.64,1.12),(-.38,1.54),(-.15,1.638),
                (.83,1.638),(1.15,1.58),(1.43,1.36),
                (1.68,1.03),(1.80,.65)]
    rings = []
    for y, top in stations:
        shoulder = top-.075
        w = side_x(shoulder)
        rings.append([(-.56,y,.32),(.56,y,.32),
                      (side_x(1.0),y,min(1.0,shoulder)),
                      (w,y,shoulder),(.43,y,top),
                      (-.43,y,top),(-w,y,shoulder),
                      (-side_x(1.0),y,min(1.0,shoulder))])
    body.loft(rings)
    # Narrow bonnet and tall tapered radiator shell, with a gently crowned top.
    rings = []
    for y,w,top in [(-1.79,.265,1.01),(-1.65,.33,1.105),
                    (-1.18,.40,1.15),(-.60,.54,1.16)]:
        rings.append([(-w,y,.34),(w,y,.34),(w,y,top-.10),
                      (w*.73,y,top-.025),(0,y,top),
                      (-w*.73,y,top-.025),(-w,y,top-.10)])
    body.loft(rings)
    # Separate rounded wings, their outer edges cover the top of each tyre.
    for sign in [-1,1]:
        for axle, ry, rz in [(-1.143,.67,.47),(1.143,.53,.43)]:
            rings = []
            for i in range(19):
                a = math.radians(-18 + i*12)
                y = axle - ry*math.cos(a)
                z = .34 + rz*math.sin(a)
                # Fender transverse crown: inner attachment to rolled outer edge.
                rings.append([(sign*.39,y,z-.075),
                              (sign*.48,y,z+.005),
                              (sign*.62,y,z+.035),
                              (sign*.7175,y,z-.015),
                              (sign*.70,y,z-.07),
                              (sign*.48,y,z-.08)])
            body.loft(rings)
        body.box((sign*.605,.12,.33),(.22,1.53,.075))
    body.finish(P+"Body", mats)
    for sign in [-1,1]:
        for i, y in enumerate([-1.143,1.143]):
            wheel = Mesh()
            # Closed tyre with bevelled shoulders, axis along X.
            rings = []
            for x,r in [(sign*.495,.255),(sign*.515,.322),
                        (sign*.655,.335),(sign*.685,.295)]:
                rings.append([(x,y+.335*0+ r*math.cos(t),.335+r*math.sin(t))
                              for t in [2*math.pi*j/20 for j in range(20)]])
            wheel.loft(rings,1)
            wheel.cylinder((sign*.688,y,.335),.225,.012,(1,0,0),7,20)
            wheel.cylinder((sign*.698,y,.335),.13,.02,(1,0,0),0,16)
            wheel.finish(P+("WheelL" if sign<0 else "WheelR")+str(i),mats)
    bumpers = Mesh()
    for y in [-1.883,1.883]:
        bumpers.box((0,y,.39),(1.33,.082,.085),2)
    bumpers.finish(P+"Bumpers", mats)
    headlights = Mesh()
    for x in [-.535,.535]:
        headlights.cylinder((x,-1.35,.925),.122,.17,(0,1,0),0,16)
        headlights.cylinder((x,-1.44,.925),.124,.025,(0,1,0),2,16)
        headlights.cylinder((x,-1.456,.925),.103,.012,(0,1,0),4,16)
        # Short stalk attaches the headlamp above its wing.
        headlights.box((x,-1.34,.81),(.055,.065,.13),0)
    headlights.finish(P+"Headlamps",mats)
    tails = Mesh()
    for x in [-.52,.52]:
        tails.cylinder((x,1.801,.57),.05,.055,(0,1,0),5,12)
    tails.finish(P+"Taillamps",mats)
    grille = Mesh()
    # Two long narrow openings with curved tops, central painted divider.
    for sign in [-1,1]:
        profile = [(.025,.43),(.248,.43),(.235,.81),(.188,1.00),
                   (.125,1.045),(.075,1.00),(.04,.84)]
        vertices = [(sign*x,-1.802,z) for x,z in profile]
        grille.add(vertices,[tuple(range(len(vertices)))],6)
        for k in range(len(profile)):
            a = Vector(vertices[k])
            b = Vector(vertices[(k+1)%len(profile)])
            direction = b-a
            grille.cylinder(tuple((a+b)/2),.012,direction.length,tuple(direction),2,8)
        for x in [.07,.105,.14,.175,.21]:
            top = 1.026-2.3*abs(x-.125)
            grille.box((sign*x,-1.818,(.45+top)/2),(.009,.012,top-.45),2)
    # Bonnet-side ventilation panels.
    for sign in [-1,1]:
        for j in range(4):
            grille.add([(sign*.419,-1.16,.91+j*.027),
                        (sign*.508,-.72,.91+j*.027),
                        (sign*.508,-.72,.922+j*.027),
                        (sign*.419,-1.16,.922+j*.027)],[(0,1,2,3)],6)
    grille.finish(P+"Grille", mats)
    plates = Mesh()
    for y in [-1.904,1.904]:
        plates.box((0,y,.315),(.48,.018,.125),6)
    plates.finish(P+"Plates",mats)
    # Glazing LAST. Each opening is a separate polygon island.
    glazing = Mesh()
    # Front screen follows the actual roof facet, offset normal by 15 mm.
    def front_z(y):
        return 1.12+(y+.64)*(.42/.26)
    ya, yb = -.594, -.414
    glazing.add([(-.46,ya-.0128,front_z(ya)+.0079),
                 (.46,ya-.0128,front_z(ya)+.0079),
                 (.43,yb-.0128,front_z(yb)+.0079),
                 (-.43,yb-.0128,front_z(yb)+.0079)],[(0,1,2,3)],3)
    # Side door and rear-quarter windows have a 15 mm outward normal offset.
    for sign in [-1,1]:
        for poly in [[(-.52,1.13),(-.32,1.455),(-.16,1.50),(.57,1.50),(.60,1.13)],
                     [(.69,1.13),(.67,1.50),(1.08,1.46),(1.32,1.275),(1.37,1.13)]]:
            glazing.add([(sign*(side_x(z)+.015),y,z+.0009) for y,z in poly],
                        [tuple(range(len(poly)))],3)
    # Rear screen on the descending roof facet, also 15 mm proud.
    ya, yb = 1.47,1.615
    def rear_z(y):
        return 1.36-(y-1.43)*(.33/.25)
    glazing.add([(-.37,ya+.012, rear_z(ya)+.009),
                 (.37,ya+.012, rear_z(ya)+.009),
                 (.38,yb+.012, rear_z(yb)+.009),
                 (-.38,yb+.012, rear_z(yb)+.009)],[(0,1,2,3)],3)
    glazing.finish(P+"Glazing",mats)
    bpy.context.view_layer.update()
    bpy.context.scene["reference_files"] = "pop-a.jpg; pop-b.jpg; pop-c.jpg; pop-d.jpg"
    bpy.context.scene["dimensions_metres"] = [3.848,1.435,1.638,2.286]
    print("Built",len(bpy.context.scene.objects),"objects")


if __name__ == "__main__":
    build()
