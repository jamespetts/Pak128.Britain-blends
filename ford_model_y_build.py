"""Photo-referenced Model Y two-door saloon; Blender 4.5, metres, front -Y."""
import bpy
import math
from mathutils import Vector, Matrix

PREFIX = "FordModelY"


def invoke(operator, **kwargs):
    for key, value in list(kwargs.items()):
        prop = operator.get_rna_type().properties.get(key)
        if prop is not None and prop.type == "ENUM":
            kwargs[key] = next(i.identifier for i in prop.enum_items if i.identifier == value)
    return operator(**kwargs)


def material(suffix, colour, metallic=0.0):
    name = PREFIX + suffix
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    node = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node.inputs["Base Color"].default_value = (*colour, 1)
    node.inputs["Metallic"].default_value = metallic
    node.inputs["Roughness"].default_value = .42
    mat.diffuse_color = (*colour, 1)
    return mat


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
        a, b, c = (n/2 for n in size)
        pts = [(x+sx*a, y+sy*b, z+sz*c) for sx, sy, sz in
               [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),
                     (1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.face([pts[i] for i in face], mat)

    def loft(self, rings, mat=0):
        self.face(rings[0][::-1], mat)
        self.face(rings[-1], mat)
        n = len(rings[0])
        for r, s in zip(rings, rings[1:]):
            for i in range(n):
                self.face([r[i], r[(i+1)%n], s[(i+1)%n], s[i]], mat)

    def cylinder(self, centre, radius, depth, axis=0, mat=0, count=20):
        c = Vector(centre)
        n = Vector((1,0,0) if axis == 0 else (0,1,0))
        u = Vector((0,1,0) if axis == 0 else (1,0,0))
        v = Vector((0,0,1))
        rings = [[tuple(c+n*(sign*depth/2)+radius*(u*math.sin(a)+v*math.cos(a)))
                  for a in [2*math.pi*i/count for i in range(count)]]
                 for sign in (-1,1)]
        self.loft(rings, mat)

    def panel(self, points, outward, mat=0, offset=.015):
        normal = (Vector(points[1])-Vector(points[0])).cross(
            Vector(points[2])-Vector(points[0])).normalized()
        if normal.dot(Vector(outward)) < 0:
            normal = -normal
            points = points[::-1]
        self.face([tuple(Vector(p)+normal*offset) for p in points], mat)

    def make(self, suffix, mats):
        mesh = bpy.data.meshes.new(PREFIX+suffix)
        mesh.from_pydata(self.v, [], self.f)
        mesh.update()
        for mat in mats:
            mesh.materials.append(mat)
        for polygon, index in zip(mesh.polygons, self.i):
            polygon.material_index = index
        ob = bpy.data.objects.new(PREFIX+suffix, mesh)
        bpy.context.collection.objects.link(ob)
        return ob


def build_shell():
    invoke(bpy.ops.object.select_all, action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint", (.10,.18,.36), .16)
    glass = material("Glass", (.19,.30,.37), .12)
    tyre = material("Tyre", (.018,.021,.024))
    black = material("Black", (.025,.029,.034))
    chrome = material("Chrome", (.65,.69,.71), .72)
    cream = material("WheelCream", (.66,.62,.48), .12)
    lamp = material("Headlamp", (.80,.84,.72), .2)
    red = material("TailRed", (.55,.015,.018))
    p = Parts()
    # Low chassis also intersects the inner faces of all four tyres.
    p.box((0,0,.36),(1.065,3.08,.13),1)
    # Bonnet: long, narrow, nearly level, with a slightly crowned top.
    rings = []
    for y,w,h in [(-1.555,.285,1.12),(-1.45,.34,1.15),
                  (-1.15,.395,1.17),(-.68,.475,1.18),(-.32,.535,1.19)]:
        rings.append([(-w,y,.47),(-w,y,h-.07),(-w*.83,y,h),
                      (0,y,h+.018),(w*.83,y,h),(w,y,h-.07),(w,y,.47)])
    p.loft(rings)
    # Main saloon lower body and short rounded boot.
    rings = []
    for y,w,h,b in [(-.34,.535,1.19,.39),(.45,.55,1.16,.36),
                    (1.22,.55,1.14,.38),(1.43,.53,1.08,.41),
                    (1.58,.46,.91,.43),(1.635,.38,.76,.46)]:
        rings.append([(-w*.93,y,b),(-w,y,b+.08),(-w,y,h-.045),
                      (-w*.88,y,h),(w*.88,y,h),(w,y,h-.045),
                      (w,y,b+.08),(w*.93,y,b)])
    p.loft(rings)
    # Explicit planar cabin faces keep every window's substrate unambiguous.
    # Side glazing lies on x = .55 - (z-1.14)*(.045/.43).
    for side in (-1,1):
        p.face([(side*.55,-.34,1.14),(side*.55,1.43,1.14),
                (side*.505,1.30,1.57),(side*.505,-.19,1.57)])
    p.face([(-.55,-.34,1.14),(.55,-.34,1.14),
            (.505,-.19,1.57),(-.505,-.19,1.57)])
    p.face([(-.55,1.43,1.14),(.55,1.43,1.14),
            (.505,1.30,1.57),(-.505,1.30,1.57)])
    rings = []
    for y,h in [(-.19,1.60),(-.10,1.65),(.10,1.676),
                (1.10,1.676),(1.30,1.62)]:
        rings.append([(-.505,y,1.57),(-.45,y,h-.02),
                      (0,y,h),(.45,y,h-.02),(.505,y,1.57)])
    p.loft(rings)
    # Separate wings and running boards, retained within the one body object.
    for side in (-1,1):
        for axle,front in [(-1.13,True),(1.156,False)]:
            angles = [math.radians(-105+i*15) for i in range(15)]
            sections = []
            for a in angles:
                section = []
                for x,r in [(.425,.37),(.47,.43),(.59,.445),(.705,.385)]:
                    section.append((side*x,axle+r*math.sin(a),.355+r*math.cos(a)))
                for x,r in [(.705,.35),(.59,.41),(.47,.395),(.425,.335)]:
                    section.append((side*x,axle+r*math.sin(a),.355+r*math.cos(a)))
                sections.append(section)
            p.loft(sections,1)
            if front:
                p.loft([
                    [(side*.43,-.82,.62),(side*.69,-.82,.62),
                     (side*.69,-.82,.56),(side*.43,-.82,.56)],
                    [(side*.44,-.52,.39),(side*.69,-.52,.39),
                     (side*.69,-.52,.32),(side*.44,-.52,.32)],
                    [(side*.44,-.24,.355),(side*.69,-.24,.355),
                     (side*.69,-.24,.29),(side*.44,-.24,.29)]],1)
        p.box((side*.575,.40,.325),(.23,1.48,.075),1)
        # Simple door seam and small handle, both attached to the body.
        p.box((side*.552,.68,.79),(.006,.012,.65),1)
        p.box((side*.56,-.20,1.045),(.02,.12,.022),2)
        # Bonnet louvre marks; six separate raised dark strips each side.
        for i in range(6):
            y = -.89+i*.07
            x = .395+(y+1.15)*(.08/.47)
            p.face([(side*(x+.006),y,.74),(side*(x+.010),y+.025,.74),
                    (side*(x+.035),y+.10,1.045),(side*(x+.028),y+.075,1.045)],1)
    body = p.make("Body",[paint,black,chrome])
    # Large thin tyres, cream wire-wheel approximation and bright centre caps.
    for side in (-1,1):
        for i,y in enumerate((-1.13,1.156)):
            w = Parts()
            w.cylinder((side*.61,y,.355),.355,.17,mat=0)
            w.cylinder((side*.699,y,.355),.252,.009,mat=1)
            w.cylinder((side*.705,y,.355),.079,.001,mat=2)
            for j in range(12):
                a = j*math.pi/6
                w.face([(side*.704,y+r*math.sin(t),.355+r*math.cos(t))
                        for r,t in [(.085,a-.07),(.245,a-.018),
                                    (.245,a+.018),(.085,a+.07)]],2)
            w.make("Wheel"+("L" if side<0 else "R")+str(i),[tyre,cream,chrome])
    bumpers = Parts()
    # Curved chrome bars; total model length is exactly 3.556 m.
    for end in (-1,1):
        stations = []
        for x in [-.66,-.48,-.20,0,.20,.48,.66]:
            y = end*(1.742-.10*(abs(x)/.66)**2)
            stations.append([(x,y-.036,.32),(x,y+.036,.32),
                             (x,y+.036,.38),(x,y-.036,.38)])
        bumpers.loft(stations)
    bumpers.make("Bumpers",[chrome])
    lamps = Parts()
    for side in (-1,1):
        lamps.cylinder((side*.43,-1.40,.88),.125,.13,axis=1,mat=0,count=16)
        lamps.cylinder((side*.43,-1.469,.88),.104,.012,axis=1,mat=1,count=16)
        lamps.box((side*.43,-1.40,.75),(.045,.055,.09),2)
    lamps.make("Headlamps",[chrome,lamp,black])
    tail = Parts()
    tail.cylinder((-.43,1.595,.71),.048,.038,axis=1,mat=0,count=12)
    tail.cylinder((-.43,1.617,.71),.035,.008,axis=1,mat=1,count=12)
    tail.make("Taillamp",[black,red])
    grille = Parts()
    outline = [(-.235,1.115),(-.285,1.06),(-.265,.70),
               (-.18,.40),(0,.32),(.18,.40),(.265,.70),
               (.285,1.06),(.235,1.115)]
    grille.face([(x,-1.572,z) for x,z in outline],0)
    grille.face([(x*.91,-1.582,.74+(z-.74)*.95) for x,z in outline],1)
    for x in [-.22,-.18,-.14,-.10,-.06,-.02,.02,.06,.10,.14,.18,.22]:
        low = .365+1.1*abs(x)
        grille.box((x,-1.59,(1.08+low)/2),(.012,.012,1.08-low),0)
    grille.make("Grille",[chrome,black])
    plates = Parts()
    plates.box((0,-1.67,.465),(.40,.025,.13))
    plates.box((0,1.657,.62),(.38,.025,.12))
    plates.make("Plates",[black])
    sc = bpy.context.scene
    sc.unit_settings.system = next(i.identifier for i in
        sc.unit_settings.bl_rna.properties["system"].enum_items if i.identifier == "METRIC")
    sc.unit_settings.scale_length = 1
    invoke(bpy.ops.object.select_all, action="SELECT")
    bpy.context.view_layer.objects.active = body
    print("SHELL",len(sc.objects),"objects; glazing intentionally pending")


def build_glazing():
    if bpy.data.objects.get(PREFIX+"Glazing"):
        raise RuntimeError("Glazing already exists")
    glass = bpy.data.materials[PREFIX+"Glass"]
    g = Parts()
    # The cabin's front surface is the ruled plane between the belt and
    # shoulder rings: y=-.34+.15*t, z=1.14+.43*t.
    def front(u,t):
        return (u*(.55-.045*t),-.34+.15*t,1.14+.43*t)
    g.panel([front(-.89,.17),front(.89,.17),front(.89,.94),
             front(-.89,.94)],(0,-1,.3))
    # Side windows occupy the planar main cabin sides. The B pillar divides
    # the large single door window from the rear quarter window (two doors).
    def sx(z):
        return .55-(z-1.14)*(.045/.43)
    for side in (-1,1):
        def point(y,z):
            return (side*sx(z),y,z)
        for yz in [[(-.27,1.18),(.60,1.18),(.60,1.515),
                    (-.15,1.515),(-.21,1.44)],
                   [(.69,1.18),(1.29,1.18),(1.23,1.515),(.69,1.515)]]:
            g.panel([point(y,z) for y,z in yz],(side,0,.1))
    # Small rear pane, outside the rear roof/body slope.
    # Actual rear surface connects y1.30,z1.57 to y1.43,z1.14.
    def rear(u,t):
        return (u*(.505+.045*t),1.30+.13*t,1.57-.43*t)
    g.panel([rear(-.58,.25),rear(.58,.25),rear(.58,.68),
             rear(-.58,.68)],(0,1,.2))
    g.make("Glazing",[glass])
    print("GLAZING",len(g.f),"panels, 0.015 m outward offset; total objects",
          len(bpy.context.scene.objects))


def bbox(objects):
    points = [ob.matrix_world @ Vector(c) for ob in objects for c in ob.bound_box]
    lo = [min(p[i] for p in points) for i in range(3)]
    hi = [max(p[i] for p in points) for i in range(3)]
    return {"min":lo,"max":hi,"size":[hi[i]-lo[i] for i in range(3)]}


def finish_normals():
    import bmesh
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH" or not ob.name.startswith(PREFIX) or "Glazing" in ob.name:
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()
    print("NORMALS_FINISHED; glazing outward normals preserved")


def save_and_export(directory):
    import os
    import json
    master = os.path.join(directory,"ford-model-y.blend")
    dae = os.path.join(directory,"ford-model-y.dae")
    if os.path.exists(master) or os.path.exists(dae):
        raise RuntimeError("Refusing to overwrite an existing asset")
    objects = [o for o in bpy.context.scene.objects if o.name.startswith(PREFIX)]
    assert len(objects) == 11
    assert bpy.data.materials[PREFIX+"Paint"].name == "FordModelYPaint"
    print("MASTER_BBOX",json.dumps(bbox(objects)))
    bpy.ops.wm.save_as_mainfile(filepath=master)
    # Use mesh-coordinate scaling, with identities on every exported object.
    # Keep original object names in the interchange; originals are temporarily
    # unlinked, not renamed, and are restored after the round trip.
    scene = bpy.context.scene
    links = {ob:list(ob.users_collection) for ob in objects}
    original_names = {ob:ob.name for ob in objects}
    for ob in objects:
        ob.name = "MASTER_"+ob.name
        for collection in list(ob.users_collection):
            collection.objects.unlink(ob)
    clones = []
    transform = Matrix.Diagonal((.70942,.56754,.70942,1))
    for ob in objects:
        clone = ob.copy()
        clone.data = ob.data.copy()
        clone.name = original_names[ob]
        clone.data.transform(transform @ ob.matrix_world)
        clone.matrix_world = Matrix.Identity(4)
        scene.collection.objects.link(clone)
        clones.append(clone)
    invoke(bpy.ops.object.select_all,action="DESELECT")
    for clone in clones:
        clone.select_set(True)
    bpy.context.view_layer.objects.active = clones[0]
    bpy.ops.wm.collada_export(filepath=dae,selected=True,check_existing=False)
    for ob in clones:
        bpy.data.objects.remove(ob,do_unlink=True)
    before = set(bpy.data.objects)
    bpy.ops.wm.collada_import(filepath=dae)
    imported = [ob for ob in bpy.data.objects if ob not in before]
    meshes = [ob for ob in imported if ob.type == "MESH"]
    bpy.context.view_layer.update()
    print("ROUND_TRIP",json.dumps({"objects":len(meshes),"bbox":bbox(meshes),
                                 "names":[o.name for o in meshes]}))
    # Quantify wheel/body overlap of the actual imported bounding boxes.
    body = next(ob for ob in meshes if ob.name == PREFIX+"Body")
    body_bounds = bbox([body])
    overlaps = {}
    for wheel in [ob for ob in meshes if "Wheel" in ob.name]:
        wb = bbox([wheel])
        overlaps[wheel.name] = [min(wb["max"][i],body_bounds["max"][i])-
                               max(wb["min"][i],body_bounds["min"][i]) for i in range(3)]
    print("WHEEL_BODY_BBOX_OVERLAPS",json.dumps(overlaps))
    for ob in imported:
        bpy.data.objects.remove(ob,do_unlink=True)
    for ob in objects:
        ob.name = original_names[ob]
        for collection in links[ob]:
            collection.objects.link(ob)
    invoke(bpy.ops.object.select_all,action="SELECT")
    bpy.context.view_layer.objects.active = objects[0]
    print("SAVED",master,dae)


if __name__ == "__main__":
    build_shell()
