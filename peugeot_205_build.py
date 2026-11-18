"""Photo-referenced Peugeot 205 five-door, live Blender 4.5 geometry tooling."""
import bpy
import bmesh
import math
from mathutils import Vector

P = "Peugeot205"


def material(suffix, rgb, roughness=0.7):
    name = P + suffix
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    node = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node.inputs["Base Color"].default_value = (*rgb, 1)
    node.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = (*rgb, 1)
    return mat


def mesh(name, verts, faces, mat):
    data = bpy.data.meshes.new(P + name)
    data.from_pydata(verts, [], faces)
    data.materials.append(mat)
    data.update()
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    ob = bpy.data.objects.new(P + name, data)
    bpy.context.collection.objects.link(ob)
    return ob


def box(name, center, size, mat):
    x, y, z = center
    a, b, c = [v / 2 for v in size]
    return mesh(name, [(x+i*a, y+j*b, z+k*c)
                       for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                                     (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]],
                [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                 (2,3,7,6),(3,0,4,7)], mat)


def panel(name, points, mat, normal, gap=0.015, thickness=0.003):
    n = Vector(normal).normalized()
    pts = [Vector(p) + n * gap for p in points]
    v = [tuple(p) for p in pts] + [tuple(p+n*thickness) for p in pts]
    k = len(pts)
    f = [tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]
    f += [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
    return mesh(name,v,f,mat)


def join(name, objects):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    objects[0].name = P+name
    return objects[0]


def loft(name, rings, mat):
    verts = [p for ring in rings for p in ring]
    n = len(rings[0])
    faces = [tuple(range(n-1,-1,-1))]
    for j in range(len(rings)-1):
        for i in range(n):
            faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    faces.append(tuple((len(rings)-1)*n+i for i in range(n)))
    return mesh(name,verts,faces,mat)


def wheel(name, x, y, rubber, hub):
    rings=[]
    # Each wheel includes its steel hub, avoiding detached hub objects.
    sign = 1 if x > 0 else -1
    for xx,r in [(x-sign*.083,.255),(x-sign*.073,.28),
                 (x+sign*.073,.28),(x+sign*.083,.252),
                 (x+sign*.085,.179)]:
        rings.append([(xx,y+math.sin(i*math.tau/16)*r,.28+math.cos(i*math.tau/16)*r)
                      for i in range(16)])
    ob=loft(name,rings,rubber)
    ob.data.materials.append(hub)
    for p in ob.data.polygons:
        if all(math.hypot(ob.data.vertices[i].co.y-y,
                          ob.data.vertices[i].co.z-.28) <= .180 for i in p.vertices):
            p.material_index=1
    return ob


def tail_lamps(red, amber):
    tails=[]
    plan=[(.485,1.817),(.695,1.817),(.737,1.720),(.753,1.550),
          (.735,1.548),(.720,1.707),(.680,1.798),(.485,1.798)]
    for s in [-1,1]:
        tails.append(loft("TailWrap",
                          [[(s*x,y,z) for x,y in plan] for z in [.565,.774]],red))
        tails.append(box("TailAmber",(s*.589,1.824,.735),(.19,.013,.052),amber))
    return join("Taillamps",tails)


def build():
    # Explicit user instruction: clear by select-all/delete, not File > New.
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint=material("Paint",(.86,.86,.82))
    black=material("Plastic",(.035,.042,.046))
    tire=material("Rubber",(.022,.025,.028))
    glass=material("Glass",(.075,.14,.19),.28)
    silver=material("Silver",(.46,.48,.48))
    lamp=material("Headlamp",(.82,.84,.72))
    amber=material("Amber",(.8,.29,.025))
    red=material("TailRed",(.56,.025,.025))
    white=material("PlateWhite",(.87,.88,.82))
    yellow=material("PlateYellow",(.92,.61,.035))
    # Landmarks estimated from 205-a/b: bonnet about a quarter of the length,
    # shallow belt rise, almost level roof, and inclined hatch.
    stations=[(-1.80,.685,.715),(-1.67,.753,.765),(-1.16,.786,.810),
              (-.90,.778,.845),(-.35,.782,.850),(.45,.786,.860),
              (1.27,.768,.875),(1.72,.720,.855),(1.80,.680,.790)]
    rings=[]
    for y,w,z in stations:
        rings.append([(-w*.91,y,.22),(w*.91,y,.22),
                      (w,y,.48),(w,y,z-.045),(w*.96,y,z),
                      (-w*.96,y,z),(-w,y,z-.045),(-w,y,.48)])
    lower=loft("LowerBody",rings,paint)
    # Cabin side is a single inclined plane: x=.755-.25*(z-.845).
    section=[(-.90,.845),(-.36,1.31),(-.20,1.35),(1.03,1.35),
             (1.18,1.28),(1.73,.845)]
    verts=[(s*(.755-.25*(z-.845)),y,z) for s in [-1,1] for y,z in section]
    n=len(section)
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    cabin=mesh("Cabin",verts,faces,paint)
    body=join("Body",[lower,cabin])
    for y in [-1.1535,1.2665]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.300,depth=1.95,
                                           location=(0,y,.28),rotation=(0,math.pi/2,0))
        cutter=bpy.context.object
        bpy.context.view_layer.objects.active=body
        mod=body.modifiers.new("Wheel opening","BOOLEAN")
        mod.operation="DIFFERENCE"
        mod.object=cutter
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter,do_unlink=True)
    wheels=[wheel("Wheel"+side+str(i),s*.699,y,tire,silver)
            for side,s in [("L",-1),("R",1)]
            for i,y in enumerate([-1.1535,1.2665])]
    # Small rolled painted lips, not the wide black GTi arch extensions.
    lips=[]
    for s in [-1,1]:
        for y in [-1.1535,1.2665]:
            vv=[]
            x=s*(.780 if y<0 else .761)
            for radius in [.300,.314]:
                for i in range(13):
                    a=i*math.pi/12
                    vv.append((x,y+math.cos(a)*radius,.28+math.sin(a)*radius))
            lips.append(mesh("ArchLip",vv,[(i,i+1,i+14,i+13) for i in range(12)],paint))
    body=join("Body",[body]+lips)
    bumpers=[]
    for y in [-1.7935,1.7935]:
        bumpers.append(box("Bumper",(0,y,.435),(1.41,.104 if y<0 else .12,.155),black))
    # Side rubbing strips and door handles share the bumper object.
    for s in [-1,1]:
        bumpers.append(box("SideStrip",(s*.783,.24,.497),(.015,1.92,.034),black))
        for y in [.17,1.16]:
            bumpers.append(box("Handle",(s*.778,y,.79),(.017,.14,.033),black))
    join("Bumpers",bumpers)
    heads=[]
    for s in [-1,1]:
        heads.append(panel("Headlamp",[(s*.365,-1.816,.557),(s*.687,-1.810,.566),
                                      (s*.659,-1.792,.724),(s*.420,-1.797,.731)],
                           lamp,(0,-1,0),.010))
        heads.append(panel("Indicator",[(s*.690,-1.777,.565),(s*.752,-1.701,.58),
                                       (s*.739,-1.685,.735),(s*.663,-1.746,.726)],
                           amber,(s*.7,-.7,0),.010))
    join("Headlamps",heads)
    tail_lamps(red,amber)
    grille=[panel("Grille", [(-.37,-1.813,.56),(.37,-1.813,.56),
                             (.423,-1.793,.73),(-.423,-1.793,.73)],black,(0,-1,0),.004)]
    for z in [.603,.653,.704]:
        grille.append(box("GrilleSlat",(0,-1.827,z),(.73,.009,.012),paint))
    # Deliberately low-poly raised silver Peugeot lion emblem.
    grille.append(panel("Lion", [(-.024,-1.839,.588),(.020,-1.839,.588),
                                 (.029,-1.839,.610),(.006,-1.839,.634),
                                 (.026,-1.839,.662),(.020,-1.839,.706),
                                 (-.008,-1.839,.720),(-.025,-1.839,.695),
                                 (-.011,-1.839,.677),(-.024,-1.839,.651),
                                 (-.005,-1.839,.626)],silver,(0,-1,0),0))
    join("Grille",grille)
    join("Plates",[box("FrontPlate",(0,-1.851,.411),(.36,.005,.105),white),
                   box("RearPlate",(0,1.851,.657),(.36,.005,.105),yellow)])
    mirrors=[]
    # Kept within stated overall width for the small-sprite export envelope.
    for s in [-1,1]:
        mirrors.append(box("Mirror",(s*.750,-.704,.908),(.072,.145,.083),black))
    join("Mirrors",mirrors)
    # Glazing is built LAST. Each disconnected closed panel sits 15 mm beyond
    # its exact supporting body plane; no panel is embedded in the paint.
    windows=[]
    def ws(z):
        return -.90+(z-.845)*.54/.465
    windows.append(panel("Windscreen",[(-.688,ws(.89),.89),(.688,ws(.89),.89),
                                       (.590,ws(1.278),1.278),(-.590,ws(1.278),1.278)],
                         glass,(0,-.465,.54)))
    def side(s, yz):
        return [(s*(.755-.25*(z-.845)),y,z) for y,z in yz]
    for s in [-1,1]:
        windows.append(panel("FrontDoorGlass",side(s,[(-.791,.889),(.285,.889),
                                                    (.265,1.297),(-.319,1.278)]),
                             glass,(s,0,.25)))
        windows.append(panel("RearDoorGlass",side(s,[(.362,.889),(1.354,.902),
                                                   (1.387,.958),(1.073,1.275),
                                                   (.341,1.297)]),
                             glass,(s,0,.25)))
    # Hatch plane joins (1.18,1.28) and (1.73,.845).
    def hatch(z):
        return 1.73-(z-.845)*.55/.435
    windows.append(panel("RearWindow",[(-.647,hatch(.934),.934),(.647,hatch(.934),.934),
                                       (.584,hatch(1.253),1.253),(-.584,hatch(1.253),1.253)],
                         glass,(0,.435,.55)))
    glazing=join("Glazing",windows)
    glazing["panel_gap_metres"]=.015
    glazing["panel_count"]=6
    scene=bpy.context.scene
    scene.unit_settings.scale_length=1
    bpy.context.view_layer.update()
    objs=[o for o in scene.objects if o.type=="MESH"]
    points=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
    print("PEUGEOT205",len(objs),"bbox",
          [round(max(p[i] for p in points)-min(p[i] for p in points),6) for i in range(3)])
    return objs
