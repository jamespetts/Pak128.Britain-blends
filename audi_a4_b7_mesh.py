"""Audi A4 B7 saloon: photograph-referenced mesh operations for live Blender 4.5."""
import bpy
import bmesh
import math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

P = "AudiA4B7"
# y, body half-width, shoulder z, crown half-width, crown z, metres.
# Shape measured from the supplied front/rear three-quarter photographs;
# published overall dimensions calibrate the perspective estimates.
STATIONS = [
    (-2.293, .740, .700, .660, .850),
    (-2.220, .817, .810, .742, .912),
    (-1.700, .886, .920, .788, .985),
    (-1.000, .886, .980, .786, 1.035),
    (-.680, .875, .990, .728, 1.255),
    (-.280, .862, .998, .680, 1.402),
    (.220, .858, 1.005, .680, 1.427),
    (.730, .858, 1.010, .665, 1.398),
    (1.150, .873, 1.015, .727, 1.185),
    (1.460, .880, 1.010, .788, 1.060),
    (1.990, .853, .990, .779, 1.045),
    (2.200, .808, .915, .746, 1.000),
    (2.293, .740, .860, .693, .960),
]

def mat(suffix, rgb, metal=0):
    name = P + suffix
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    node = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value = (*rgb, 1)
    node.inputs['Metallic'].default_value = metal
    node.inputs['Roughness'].default_value = .34
    m.diffuse_color = (*rgb, 1)
    return m

def mesh(name, vertices, faces, material):
    data = bpy.data.meshes.new(P + name)
    data.from_pydata(vertices, [], faces)
    data.update()
    ob = bpy.data.objects.new(P + name, data)
    bpy.context.collection.objects.link(ob)
    data.materials.append(material)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    return ob

def join(objects, name):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects) > 1:
        bpy.ops.object.join()
    objects[0].name = P + name
    return objects[0]

def box(name, location, size, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    ob = bpy.context.object
    ob.name = P + name
    ob.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(material)
    if bevel:
        modifier = ob.modifiers.new("RoundedEdges", 'BEVEL')
        modifier.width = bevel
        modifier.segments = 2
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    return ob

def props(y):
    for a, b in zip(STATIONS, STATIONS[1:]):
        if a[0] <= y <= b[0]:
            t = (y-a[0])/(b[0]-a[0])
            return [a[i]*(1-t)+b[i]*t for i in range(1, 5)]
    raise ValueError(y)

def side(s, y, t):
    w, shoulder, tw, top = props(y)
    return (s*(w*(1-t)+tw*t), y, shoulder*(1-t)+(top-.026)*t)

def top(y, f):
    w, shoulder, tw, z = props(y)
    return (tw*f, y, z-max(0, (abs(f)-.60)/.40)*.026)

def body_tree():
    body = bpy.data.objects[P+'Body']
    return BVHTree.FromPolygons([v.co for v in body.data.vertices],
                               [list(p.vertices) for p in body.data.polygons])

def panel(name, points, material, tree, outer=.012, inner=.006):
    outside, underside = [], []
    for point in points:
        q, normal, _, _ = tree.find_nearest(Vector(point))
        outside.append(tuple(q + normal*outer))
        underside.append(tuple(q + normal*inner))
    n = len(points)
    return mesh(name, outside+underside,
                [tuple(range(n)), tuple(reversed(range(n, n*2)))] +
                [(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)], material)

def build_shell():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint = mat('Paint', (.64, .66, .67), .25)
    rubber = mat('Rubber', (.020, .023, .028))
    alloy = mat('Alloy', (.58, .61, .65), .65)
    dark = mat('Dark', (.018, .023, .030))
    white = mat('Headlamp', (.80, .87, .91), .1)
    red = mat('Tail', (.62, .025, .030))
    plate = mat('Plate', (.87, .88, .82))
    yellow = mat('RearPlate', (.91, .65, .045))
    vertices = []
    # Narrow change in slope at shoulder makes the continuous flank crease.
    for y, w, shoulder, tw, z in STATIONS:
        vertices.extend([
            (-w*.96, y, .23), (-w, y, .46),
            (-w*.995, y, shoulder-.055), (-w, y, shoulder),
            (-tw, y, z-.026), (-tw*.60, y, z),
            (tw*.60, y, z), (tw, y, z-.026),
            (w, y, shoulder), (w*.995, y, shoulder-.055),
            (w, y, .46), (w*.96, y, .23)])
    count = 12
    faces = [tuple(reversed(range(count)))]
    for j in range(len(STATIONS)-1):
        for k in range(count):
            faces.append((j*count+k, j*count+(k+1)%count,
                          (j+1)*count+(k+1)%count, (j+1)*count+k))
    faces.append(tuple(range(len(vertices)-count, len(vertices))))
    body = mesh('Body', vertices, faces, paint)
    wheels = []
    for y in (-1.380, 1.268):
        for s in (-1, 1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.335, depth=.245,
                location=(s*.884, y, .316), rotation=(0, math.pi/2, 0))
            cutter = bpy.context.object
            bpy.context.view_layer.objects.active = body
            modifier = body.modifiers.new('WheelArch', 'BOOLEAN')
            modifier.object = cutter
            bpy.ops.object.modifier_apply(modifier=modifier.name)
            bpy.data.objects.remove(cutter, do_unlink=True)
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.316, depth=.200,
                location=(s*.785, y, .316), rotation=(0, math.pi/2, 0))
            tyre = bpy.context.object
            tyre.data.materials.append(rubber)
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.224, depth=.012,
                location=(s*.886, y, .316), rotation=(0, math.pi/2, 0))
            hub = bpy.context.object
            hub.data.materials.append(alloy)
            wheels.append(join([tyre, hub], 'Wheel'+str(len(wheels)+1)))
    bpy.context.view_layer.objects.active = body
    modifier = body.modifiers.new('BodyEdgeRounding', 'BEVEL')
    modifier.width = .021
    modifier.segments = 2
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()
    tree = body_tree()
    bumpers = []
    for y in (-2.235, 2.235):
        bumpers.append(box('Bumper', (0, y, .410), (1.48, .096, .23), paint, .045))
    # Nose lateral lower intakes, fitted inside the painted lower bumper.
    for s in (-1, 1):
        bumpers.append(box('Intake', (s*.585, -2.286, .390),
                           (.30, .012, .105), dark, .022))
    join(bumpers, 'Bumpers')
    heads, tails = [], []
    for s in (-1, 1):
        heads.append(panel('SweptHeadlamp', [
            (s*.440, -2.296, .715), (s*.735, -2.296, .755),
            (s*.807, -2.225, .820), (s*.762, -2.225, .883),
            (s*.455, -2.296, .858)], white, tree))
        tails.append(panel('TailFace', [
            (s*.430, 2.294, .735), (s*.721, 2.294, .735),
            (s*.736, 2.294, .925), (s*.505, 2.294, .933)],
            red, tree))
        for a, b in [(2.00, 2.20), (2.20, 2.28)]:
            tails.append(panel('TailWrap', [
                (s*props(a)[0], a, .743), (s*props(b)[0], b, .743),
                (s*props(b)[0], b, .923), (s*props(a)[0], a, .970)],
                red, tree))
    join(heads, 'Headlamps')
    join(tails, 'Taillamps')
    # Full-height single-frame grille: layered strips follow the nose surface.
    grille = []
    bands = [(.295, .320), (.355, .365), (.470, .395), (.620, .420),
             (.760, .438), (.870, .430)]
    for (za, xa), (zb, xb) in zip(bands, bands[1:]):
        grille.append(panel('GrilleFrame',
            [(-xa,-2.294,za),(xa,-2.294,za),(xb,-2.294,zb),(-xb,-2.294,zb)],
            alloy, tree, .018, .012))
        grille.append(panel('GrilleInset',
            [(-xa+.018,-2.294,za+.006),(xa-.018,-2.294,za+.006),
             (xb-.018,-2.294,zb-.006),(-xb+.018,-2.294,zb-.006)],
            dark, tree, .021, .019))
    # Four-ring badge on the dark grille, at a deliberately simple sprite scale.
    for x in (-.120, -.040, .040, .120):
        v, f = [], []
        for i in range(16):
            a = i*math.tau/16
            for r in (.050, .035):
                v.append((x+r*math.cos(a), -2.320, .758+r*.78*math.sin(a)))
        for i in range(16):
            f.append((i*2, (i*2+2)%32, (i*2+3)%32, i*2+1))
        grille.append(mesh('BadgeRing', v, f, alloy))
    join(grille, 'Grille')
    join([box('FrontPlate', (0,-2.322,.565), (.47,.010,.112), plate,.008),
          box('RearPlate', (0,2.306,.710), (.47,.010,.112), yellow,.008)], 'Plates')
    mirrors = []
    for s in (-1, 1):
        mirrors.append(box('Mirror', (s*.841,-.775,1.060),
                           (.13,.21,.12), paint,.035))
    join(mirrors, 'Mirrors')
    bpy.context.scene.unit_settings.scale_length = 1
    print('SHELL_BUILT', len(bpy.context.scene.objects))

def build_glazing():
    tree = body_tree()
    glass = mat('Glass', (.055,.115,.160), .15)
    panels = []
    def add(name, points):
        # Clip the window outline against each supporting body triangle. Unlike
        # projecting just perimeter vertices, this cannot form an embedded chord
        # across a change of slope in the supporting shell.
        axes = (0, 1) if name in ('Windscreen','RearScreen') else (1, 2)
        missing = next(i for i in range(3) if i not in axes)
        outline = [Vector((p[axes[0]],p[axes[1]])) for p in points]
        body = bpy.data.objects[P+'Body']
        for face in body.data.polygons:
            normal = face.normal.copy()
            if missing == 2 and normal.z < .2:
                continue
            if missing == 0 and normal.x*points[0][0] < .3:
                continue
            coords = [body.data.vertices[i].co.copy() for i in face.vertices]
            for triangle in tessellate_polygon([coords]):
                if isinstance(triangle[0], int):
                    triangle = [coords[i] for i in triangle]
                triangle_normal=(triangle[1]-triangle[0]).cross(triangle[2]-triangle[0])
                if triangle_normal.length < 1e-10:
                    continue
                triangle_normal.normalize()
                if triangle_normal.dot(face.normal)<0:
                    triangle_normal.negate()
                normal=triangle_normal
                projected = [Vector((p[axes[0]],p[axes[1]])) for p in triangle]
                def cross(a,b):
                    return a.x*b.y-a.y*b.x
                orientation = cross(projected[1]-projected[0],
                                    projected[2]-projected[0])
                if abs(orientation) < 1e-10:
                    continue
                sign = 1 if orientation > 0 else -1
                poly = list(outline)
                for i in range(3):
                    a,b = projected[i],projected[(i+1)%3]
                    result = []
                    if not poly:
                        break
                    previous = poly[-1]
                    dp = cross(b-a,previous-a)*sign
                    for current in poly:
                        dc = cross(b-a,current-a)*sign
                        if (dc >= 0) != (dp >= 0):
                            result.append(previous+(current-previous)*(dp/(dp-dc)))
                        if dc >= 0:
                            result.append(current)
                        previous,dp = current,dc
                    poly = result
                if len(poly)<3:
                    continue
                area = sum(cross(poly[i],poly[(i+1)%len(poly)])
                           for i in range(len(poly)))
                if abs(area)<1e-9:
                    continue
                surface=[]
                for v in poly:
                    q=Vector((0,0,0))
                    q[axes[0]],q[axes[1]]=v
                    q[missing]=(normal.dot(triangle[0])-
                        sum(normal[k]*q[k] for k in axes))/normal[missing]
                    surface.append(q)
                n=len(surface)
                vertices=[tuple(q+normal*.018) for q in surface]
                vertices += [tuple(q+normal*.016) for q in surface]
                faces=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
                faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
                panels.append(mesh(name,vertices,faces,glass))
    # All individual pieces lie wholly 12-18 mm outside their supporting facets.
    # Crown and station subdivisions avoid chords through curved body surfaces.
    for a, b in [(-.947,-.680),(-.680,-.305)]:
        for fa, fb in [(-.92,-.60),(-.60,.60),(.60,.92)]:
            add('Windscreen', [top(a,fa),top(a,fb),top(b,fb),top(b,fa)])
    for a, b in [(.785,1.150),(1.150,1.405)]:
        for fa, fb in [(-.90,-.60),(-.60,.60),(.60,.90)]:
            add('RearScreen', [top(a,fa),top(a,fb),top(b,fb),top(b,fa)])
    for s in (-1, 1):
        for a,b,ta,tb in [(-.925,-.680,.12,.90),(-.680,-.280,.90,.94),
                          (-.280,.095,.94,.94)]:
            add('FrontDoorWindow', [side(s,a,.07),side(s,a,ta),
                side(s,b,tb),side(s,b,.07)])
        for a,b,ta,tb in [(.180,.730,.94,.94),(.730,1.045,.94,.65)]:
            add('RearDoorWindow', [side(s,a,.07),side(s,a,ta),
                side(s,b,tb),side(s,b,.07)])
        add('QuarterWindow', [side(s,1.105,.07),side(s,1.105,.60),
                              side(s,1.360,.08)])
    ob = join(panels, 'Glazing')
    ob['panel_surface_offset_m'] = [.016, .018]
    ob['glazing_panel_count'] = len(panels)
    print('GLAZING_BUILT', len(panels), 'panels;', len(bpy.context.scene.objects), 'objects')

def export_pak(path):
    objects = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    state = [(o, o.data, o.matrix_world.copy()) for o in objects]
    scale = Matrix.Diagonal((.70942,.56754,.70942,1))
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for ob, original, matrix in state:
            ob.data = original.copy()
            ob.data.transform(scale @ matrix)
            ob.matrix_world = Matrix.Identity(4)
            ob.select_set(True)
        bpy.context.view_layer.update()
        bpy.ops.wm.collada_export(filepath=str(path), selected=True, check_existing=False)
    finally:
        for ob, original, matrix in state:
            temporary = ob.data
            ob.data = original
            ob.matrix_world = matrix
            bpy.data.meshes.remove(temporary)
        bpy.context.view_layer.update()
