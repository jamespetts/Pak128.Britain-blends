"""Photo-referenced F10 geometry, Blender 4.5. Run through the live MCP session."""
import bpy
import math
from mathutils import Vector

PREFIX = "BMW5F10"


def invoke(operator, **kwargs):
    """Resolve enum values against this Blender's RNA before calling an operator."""
    properties = operator.get_rna_type().properties
    for key, value in list(kwargs.items()):
        prop = properties.get(key)
        if prop is not None and prop.type == "ENUM":
            kwargs[key] = next(item.identifier for item in prop.enum_items
                               if item.identifier == value)
    return operator(**kwargs)


def material(suffix, colour, metallic=0.0):
    name = PREFIX + suffix
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*colour, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = 0.36
    mat.diffuse_color = (*colour, 1)
    return mat


def mesh(name, vertices, faces, materials, indices=None):
    data = bpy.data.meshes.new(PREFIX + name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(PREFIX + name, data)
    bpy.context.collection.objects.link(obj)
    for mat in materials:
        data.materials.append(mat)
    if indices:
        for p, i in zip(data.polygons, indices):
            p.material_index = i
    return obj


class Parts:
    def __init__(self):
        self.v, self.f, self.i = [], [], []

    def face(self, points, mat=0):
        start = len(self.v)
        self.v.extend(points)
        self.f.append(tuple(range(start, len(self.v))))
        self.i.append(mat)

    def box(self, centre, size, mat=0):
        x, y, z = centre
        a, b, c = [n / 2 for n in size]
        pts = [(x+sx*a, y+sy*b, z+sz*c) for sx, sy, sz in
               [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),
                     (1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.face([pts[i] for i in face], mat)

    def cylinder_x(self, x, y, z, radius, width, mat=0, count=16):
        rings = [[(x+sign*width/2, y+radius*math.sin(2*math.pi*i/count),
                   z+radius*math.cos(2*math.pi*i/count)) for i in range(count)]
                 for sign in (-1,1)]
        self.face(rings[0][::-1], mat)
        self.face(rings[1], mat)
        for i in range(count):
            j = (i+1) % count
            self.face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]], mat)

    def make(self, name, mats):
        return mesh(name, self.v, self.f, mats, self.i)


def build():
    invoke(bpy.ops.object.select_all, action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint", (0.32, 0.39, 0.49), 0.5)
    glass = material("Glass", (0.035, 0.075, 0.105), 0.2)
    tyre = material("Tyre", (0.018, 0.021, 0.025))
    chrome = material("Chrome", (0.62, 0.67, 0.70), 0.75)
    black = material("Black", (0.012, 0.017, 0.022))
    lamp = material("Headlamp", (0.80, 0.88, 0.93), 0.25)
    red = material("TailRed", (0.65, 0.012, 0.018))
    white = material("PlateWhite", (0.90, 0.90, 0.84))
    yellow = material("PlateYellow", (0.95, 0.63, 0.035))
    # Main body: widths, bonnet/boot height and shoulder follow photos a-d.
    stations = [
        (-2.4495,.79,.88),(-2.32,.87,.94),(-1.95,.915,.99),
        (-1.52,.93,1.005),(-.86,.915,1.035),(-.15,.915,1.035),
        (.85,.925,1.035),(1.45,.93,1.045),(1.70,.915,1.055),
        (2.16,.89,1.025),(2.37,.84,.97),(2.4495,.77,.86)]
    verts = []
    for y, w, h in stations:
        verts.extend([
            (-w*.88,y,.23),(-w*.97,y,.39),(-w*.94,y,.47),
            (-w,y,.76),(-w,y,h-.065),(-w*.93,y,h),
            (w*.93,y,h),(w,y,h-.065),(w,y,.76),
            (w*.94,y,.47),(w*.97,y,.39),(w*.88,y,.23)])
    faces = [tuple(range(11,-1,-1))]
    for j in range(len(stations)-1):
        for k in range(12):
            faces.append((j*12+k,j*12+(k+1)%12,(j+1)*12+(k+1)%12,(j+1)*12+k))
    faces.append(tuple(range((len(stations)-1)*12,len(stations)*12)))
    body = mesh("Body", verts, faces, [paint])
    # Physical wheel arch cutouts; wheels extend into the remaining body.
    for y in (-1.52,1.448):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.328, depth=2.5,
                                           location=(0,y,.345), rotation=(0,math.pi/2,0))
        cutter = bpy.context.object
        boolean_type = next(i.identifier for i in bpy.types.Modifier.bl_rna.properties["type"].enum_items
                            if i.identifier == "BOOLEAN")
        mod = body.modifiers.new("WheelArch", boolean_type)
        mod.object = cutter
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter, do_unlink=True)
    # Cabin is a closed low-poly volume; its surfaces remain below separate windows.
    cv = [(-.85,-.86,1.035),(.85,-.86,1.035),
          (-.69,-.15,1.415),(.69,-.15,1.415),
          (-.69,.85,1.415),(.69,.85,1.415),
          (-.85,1.65,1.045),(.85,1.65,1.045),
          (0,-.15,1.415),(0,.85,1.415),(0,.35,1.464)]
    cabin = mesh("Cabin", cv, [(0,1,3,8,2),(2,8,10),(8,3,10),
                              (3,5,10),(5,9,10),(9,4,10),(4,2,10),
                              (4,9,5,7,6),(0,2,4,6),(1,7,5,3),(0,6,7,1)], [paint])
    invoke(bpy.ops.object.select_all, action="DESELECT")
    body.select_set(True)
    cabin.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    for side in (-1,1):
        for i,y in enumerate((-1.52,1.448)):
            p = Parts()
            p.cylinder_x(side*.795,y,.345,.345,.25,0)
            p.cylinder_x(side*.926,y,.345,.247,.010,1)
            p.cylinder_x(side*.932,y,.345,.09,.008,2)
            # Sparse dark radial divisions remain visible in preview, not required at sprite scale.
            for a in range(8):
                theta = a*math.pi/4
                pts = [(side*.937,y+r*math.sin(t),.345+r*math.cos(t))
                       for r,t in [(.10,theta-.09),(.231,theta-.04),
                                   (.231,theta+.04),(.10,theta+.09)]]
                p.face(pts,2)
            p.make("Wheel"+("L" if side<0 else "R")+str(i),[tyre,chrome,black])
    bumpers = Parts()
    bumpers.box((0,-2.456,.42),(1.45,.016,.14),0)
    bumpers.box((0,2.38,.38),(1.52,.095,.13),0)
    bumpers.make("Bumpers",[black])
    heads, tails, grille, plates, mirrors = [Parts() for _ in range(5)]
    for side in (-1,1):
        def front(points, target=heads, mat=0):
            target.face([(side*x,y,z) for x,y,z in points],mat)
        front([(.44,-2.466,.71),(.77,-2.466,.73),(.84,-2.466,.83),
               (.77,-2.466,.86),(.50,-2.466,.84)])
        # L-shaped red lamps with the outer leg continuing around the rear corner.
        tails.face([(side*x,y,z) for x,y,z in
                    [(.39,2.463,.97),(.82,2.463,.98),(.85,2.463,.92),
                     (.82,2.463,.82),(.70,2.463,.82),(.70,2.463,.89),
                     (.39,2.463,.89)]])
        tails.face([(side*x,y,z) for x,y,z in
                    [(.85,2.463,.98),(.937,1.96,1.00),(.937,1.96,.91),
                     (.92,2.24,.89),(.82,2.463,.82)]])
        # Kidney chrome polygon, with a smaller black inset and vertical ribs.
        outline = [(.025,.84),(.10,.875),(.40,.86),(.455,.80),
                   (.42,.655),(.34,.625),(.08,.64),(.025,.69)]
        front([(x,-2.457,z) for x,z in outline],grille,0)
        cx,cz = .235,.748
        front([(cx+(x-cx)*.88,-2.462,cz+(z-cz)*.84) for x,z in outline],grille,1)
        for x in (.10,.16,.22,.28,.34,.39):
            grille.box((side*x,-2.467,.752),(.009,.008,.173),0)
        mirrors.box((side*.88,-.64,1.065),(.10,.20,.105),0)
        mirrors.box((side*.853,-.60,1.025),(.07,.10,.05),1)
    heads.make("Headlamps",[lamp])
    tails.make("Taillamps",[red])
    grille.make("Grille",[chrome,black])
    plates.box((0,-2.468,.548),(.51,.012,.113),0)
    plates.box((0,2.455,.714),(.51,.012,.113),1)
    plates.make("Plates",[white,yellow])
    mirrors.make("Mirrors",[paint,black])
    # Glazing LAST. Every polygon has a normal offset of 0.015 m from the cabin.
    glazing = Parts()
    def panel(points, outward):
        n = (Vector(points[1])-Vector(points[0])).cross(Vector(points[2])-Vector(points[0])).normalized()
        if n.dot(Vector(outward)) < 0:
            n = -n
        glazing.face([tuple(Vector(p)+n*.015) for p in points])
    # Windshield points are inset within the exact underlying cabin front plane.
    def windshield(u,t):
        return (u*(.85-.16*t),-.86+.71*t,1.035+.38*t)
    panel([windshield(-.94,.06),windshield(.94,.06),
           windshield(.94,.94),windshield(-.94,.94)],(0,-1,1))
    def rear(u,t):
        return (u*(.69+.16*t),.85+.80*t,1.415-.37*t)
    panel([rear(-.94,.06),rear(.94,.06),rear(.94,.93),rear(-.94,.93)],(0,1,1))
    # Side windows: front and rear door, plus separate small rear quarter panel.
    for side in (-1,1):
        def sp(y,z):
            return (side*(.85-(z-1.035)*(.16/.38)),y,z)
        for yz in [
            [(-.76,1.065),(.13,1.065),(.13,1.385),(-.14,1.385)],
            [(.21,1.065),(1.10,1.065),(.84,1.385),(.21,1.385)],
            [(1.16,1.065),(1.53,1.065),(.94,1.34)]]:
            panel([sp(y,z) for y,z in yz],(side,0,.2))
    glazing.make("Glazing",[glass])
    sc = bpy.context.scene
    sc.unit_settings.system = next(i.identifier for i in sc.unit_settings.bl_rna.properties["system"].enum_items if i.identifier == "METRIC")
    sc.unit_settings.scale_length = 1
    invoke(bpy.ops.object.select_all, action="SELECT")
    bpy.context.view_layer.objects.active = body
    # Consistent face normals, including reflected lamp and window panels.
    for ob in list(sc.objects):
        bpy.context.view_layer.objects.active = ob
        invoke(bpy.ops.object.select_all, action="DESELECT")
        ob.select_set(True)
        invoke(bpy.ops.object.mode_set, mode="EDIT")
        invoke(bpy.ops.mesh.select_all, action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False)
        invoke(bpy.ops.object.mode_set, mode="OBJECT")
    invoke(bpy.ops.object.select_all, action="SELECT")
    bpy.context.view_layer.objects.active = body
    print("BUILT",len(sc.objects),"objects")


if __name__ == "__main__":
    build()
