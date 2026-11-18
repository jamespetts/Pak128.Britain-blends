"""Photo-referenced Turbo R mesh; run in the live Blender 4.5 editor."""
import bpy
import bmesh
import math
from mathutils import Vector

P = "BentleyTurboR"


def material(suffix, rgb, metal=0.0, rough=0.35):
    name = P + suffix
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m


def mesh(name, vertices, faces, mat):
    data = bpy.data.meshes.new(P + name)
    data.from_pydata(vertices, [], faces)
    data.update()
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(data)
    bm.free()
    ob = bpy.data.objects.new(P + name, data)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def box(name, centre, size, mat):
    x, y, z = centre
    a, b, c = [v / 2 for v in size]
    return mesh(name, [(x+sx*a, y+sy*b, z+sz*c)
                      for sx, sy, sz in [(-1,-1,-1), (1,-1,-1),
                      (1,1,-1), (-1,1,-1), (-1,-1,1), (1,-1,1),
                      (1,1,1), (-1,1,1)]],
                [(0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5),
                 (2,3,7,6), (3,0,4,7)], mat)


def join(name, objects):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    objects[0].name = P + name
    return objects[0]


def rod(name, a, b, radius, mat, count=8):
    a, b = Vector(a), Vector(b)
    axis = (b-a).normalized()
    u = axis.cross(Vector((0, 0, 1)))
    if u.length < 0.01:
        u = axis.cross(Vector((0, 1, 0)))
    u.normalize()
    v = axis.cross(u).normalized()
    verts = [tuple(p + radius*(u*math.cos(i*2*math.pi/count)
                              +v*math.sin(i*2*math.pi/count)))
             for p in (a,b) for i in range(count)]
    faces = [tuple(reversed(range(count))), tuple(range(count, 2*count))]
    faces += [(i, (i+1)%count, (i+1)%count+count, i+count) for i in range(count)]
    return mesh(name, verts, faces, mat)


def loft(name, rings, mat):
    n = len(rings[0])
    verts = [v for r in rings for v in r]
    faces = [tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))]
    faces += [(i*n+j, i*n+(j+1)%n, (i+1)*n+(j+1)%n, (i+1)*n+j)
              for i in range(len(rings)-1) for j in range(n)]
    return mesh(name, verts, faces, mat)


def build():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint", (0.07,0.15,0.10), 0.3)
    chrome = material("Chrome", (0.62,0.66,0.67), 0.8, 0.23)
    rubber = material("Rubber", (0.018,0.021,0.023), 0, 0.8)
    dark = material("Dark", (0.027,0.033,0.038))
    glass = material("Glass", (0.105,0.22,0.29), 0.25, 0.2)
    white = material("Lamp", (0.82,0.85,0.76), 0.2)
    red = material("Red", (0.55,0.015,0.018))
    amber = material("Amber", (0.85,0.24,0.015))
    plate = material("Plate", (0.86,0.87,0.78))
    yellow = material("RearPlate", (0.82,0.58,0.045))
    # Landmarks measured from turbor-b: bonnet about 35% of length, cabin
    # about 45%; nearly horizontal waist and boot. Wheelbase supplied in brief.
    wheel_ys = [-1.600, 1.461]
    ys = {-2.59, -2.36, -.74, -.24, 1.04, 1.58, 2.38, 2.59}
    for wy in wheel_ys:
        for i in range(13):
            ys.add(wy + .385*math.cos(i*math.pi/12))
    rings = []
    for y in sorted(ys):
        w = .9425 if abs(y) < 2.35 else .90
        top = 1.015 if y > -.74 else 1.005 + .015*(y+2.59)/1.85
        lower = .235
        for wy in wheel_ys:
            d = abs(y-wy)
            if d < .385:
                lower = max(lower, .35+math.sqrt(max(0,.385**2-d*d)))
        rings.append([(-w+.045,y,lower), (w-.045,y,lower),
                      (w,y,.86), (w-.035,y,top-.025),
                      (w-.105,y,top), (-w+.105,y,top),
                      (-w+.035,y,top-.025), (-w,y,.86)])
    body = [loft("Body", rings, paint)]
    cabin = [
        [(-.88,-.74,1.015),(.88,-.74,1.015),(.75,-.24,1.46),(-.75,-.24,1.46)],
        [(-.88,1.58,1.015),(.88,1.58,1.015),(.75,1.04,1.46),(-.75,1.04,1.46)]]
    body.append(loft("Cabin", cabin, paint))
    body.append(box("Roof", (0,.40,1.465), (1.50,1.28,.046), paint))
    # Thin chrome waist strip, door gaps and handles.
    for s in (-1,1):
        body.append(box("Waist", (s*.944,0,.904), (.009,4.96,.012), chrome))
        for dy in (-.70,.37,1.48):
            body.append(box("DoorSeam", (s*.942,dy,.60), (.004,.008,.55), dark))
        for dy in (.22,1.28):
            body.append(box("Handle", (s*.948,dy,.94), (.025,.16,.026), chrome))
        body.append(box("Sill", (s*.91,.05,.265), (.024,4.83,.025), chrome))
    join("Body", body)
    # Wheels intersect body laterally. Their full 245 mm tread remains inside
    # the body's nominal overall width, with bright, large alloy discs.
    for s in (-1,1):
        for i, y in enumerate(wheel_ys):
            parts = [rod("Tyre", (s*.685,y,.35), (s*.930,y,.35), .35, rubber, 24)]
            parts.append(rod("Alloy", (s*.930,y,.35), (s*.938,y,.35), .259, chrome, 24))
            parts.append(rod("Hub", (s*.939,y,.35), (s*.942,y,.35), .153, chrome, 20))
            for k in range(12):
                a = 2*math.pi*k/12
                yy, zz = y+.222*math.cos(a), .35+.222*math.sin(a)
                parts.append(rod("Vent", (s*.940,yy,zz), (s*.943,yy,zz), .019, dark, 6))
            join("Wheel%s_%s"%(s,i), parts)
    bumpers = []
    for y in (-2.579,2.579):
        bumpers.append(box("Bumper", (0,y,.405), (1.82,.12,.15), rubber))
        bumpers.append(box("BumperChrome", (0,y+math.copysign(.062,y),.433),
                           (1.80,.007,.024), chrome))
        for s in (-1,1):
            bumpers.append(box("BumperWrap", (s*.907,math.copysign(2.39,y),.405),
                               (.045,.40,.15), rubber))
    join("Bumpers", bumpers)
    head = []
    for s in (-1,1):
        head.append(box("LampSurround", (s*.643,-2.593,.777), (.49,.025,.26), chrome))
        head.append(box("LampHousing", (s*.643,-2.611,.777), (.469,.016,.237), dark))
        for x in (.525,.746):
            head.append(rod("RoundHeadlamp", (s*x,-2.62,.785),
                            (s*x,-2.633,.785), .099, white, 20))
        head.append(box("Indicator", (s*.892,-2.609,.783), (.075,.031,.207), amber))
    join("Headlamps", head)
    tails = []
    for s in (-1,1):
        tails.append(box("TailFrame", (s*.63,2.599,.762), (.55,.025,.24), chrome))
        tails.append(box("TailRed", (s*.63,2.617,.793), (.525,.018,.15), red))
        tails.append(box("TailAmber", (s*.818,2.62,.686), (.15,.018,.049), amber))
        tails.append(box("TailReverse", (s*.553,2.62,.686), (.36,.018,.049), white))
    join("Taillamps", tails)
    grille = [box("RadiatorFrame",(0,-2.596,.78),(.72,.045,.46),chrome),
              box("RadiatorDark",(0,-2.623,.78),(.65,.016,.399),dark)]
    # Physical crossed mesh, not a shader texture: survives Collada and 2.79.
    for direction in (-1,1):
        for k in range(-14,15):
            intercept = k*.037
            pts = []
            for x in (-.318,.318):
                z = direction*x+intercept
                if -.194 <= z <= .194:
                    pts.append((x,-2.637,.78+z))
            for z in (-.194,.194):
                x = (z-intercept)/direction
                if -.318 <= x <= .318:
                    pts.append((x,-2.637,.78+z))
            if len(pts) >= 2:
                grille.append(rod("MeshWire",pts[0],pts[1],.0045,chrome,4))
    grille.append(mesh("WingedBadge",[(-.105,-2.48,1.027),(-.025,-2.46,1.027),
                     (0,-2.51,1.035),(.025,-2.46,1.027),(.105,-2.48,1.027),
                     (0,-2.40,1.035)],[(0,1,2,3,4,5)],chrome))
    join("Grille",grille)
    join("Plates",[box("FrontPlate",(0,-2.644,.414),(.48,.009,.111),plate),
                   box("RearPlate",(0,2.644,.713),(.48,.009,.144),yellow)])
    mirrors = []
    for s in (-1,1):
        mirrors.append(box("MirrorStalk",(s*.876,-.56,1.065),(.08,.04,.035),chrome))
        mirrors.append(box("Mirror",(s*.905,-.53,1.095),(.075,.20,.105),paint))
        mirrors.append(box("MirrorGlass",(s*.905,-.423,1.095),(.06,.009,.080),chrome))
    join("Mirrors",mirrors)
    # Glazing is built LAST: independent disconnected panels, offset 15 mm
    # along the cabin surface normal, without an embedding modifier.
    panels = []
    front = [(-.815,-.699,1.052),(.815,-.699,1.052),
             (.709,-.278,1.426),(-.709,-.278,1.426)]
    rear = [(-.810,1.535,1.052),(.810,1.535,1.052),
            (.709,1.081,1.426),(-.709,1.081,1.426)]
    def panel(name, verts, normal):
        offset = Vector(normal).normalized()*.015
        vv = [tuple(Vector(v)+offset) for v in verts]
        panels.append(mesh(name,vv,[tuple(range(len(vv)))],glass))
        for a,b in zip(vv,vv[1:]+vv[:1]):
            panels.append(rod("WindowChrome",a,b,.008,chrome))
    panel("Windscreen",front,(0,-.445,.5))
    panel("RearWindow",rear,(0,.445,.54))
    for s in (-1,1):
        def side(y,z):
            return (s*(.88-(z-1.015)*.13/.445),y,z)
        panel("FrontDoorWindow",[side(-.676,1.055),side(.33,1.055),
              side(.33,1.425),side(-.24,1.425)],(s,0,.13/.445))
        panel("RearDoorWindow",[side(.39,1.055),side(1.40,1.055),
              side(.998,1.425),side(.39,1.425)],(s,0,.13/.445))
        panel("QuarterWindow",[side(1.44,1.055),side(1.51,1.055),
              side(1.065,1.407)],(s,0,.13/.445))
    join("Glazing",panels)
    bpy.context.scene.unit_settings.scale_length = 1.0
    bpy.context.view_layer.update()
    print("BUILT",len(bpy.context.scene.objects),"objects")


if __name__ == "__main__":
    build()
