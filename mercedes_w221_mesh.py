"""Photograph-referenced W221 S350 geometry; metres, front -Y."""
import bpy
import math
import os
import json
from mathutils import Vector, Matrix

P = "MercedesSClassW221"


def material(suffix, rgb, roughness=.6):
    m = bpy.data.materials.get(P+suffix) or bpy.data.materials.new(P+suffix)
    m.use_nodes = True
    node = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node.inputs["Base Color"].default_value = (*rgb, 1)
    node.inputs["Roughness"].default_value = roughness
    m.diffuse_color = (*rgb, 1)
    return m


def mesh(name, verts, faces, mat):
    d = bpy.data.meshes.new(P+name)
    d.from_pydata(verts, [], faces)
    d.update()
    o = bpy.data.objects.new(P+name, d)
    bpy.context.collection.objects.link(o)
    d.materials.append(mat)
    return o


def loft(name, rings, mat):
    n = len(rings[0])
    faces = [(j*n+i, j*n+(i+1)%n, (j+1)*n+(i+1)%n, (j+1)*n+i)
             for j in range(len(rings)-1) for i in range(n)]
    faces += [tuple(reversed(range(n))), tuple((len(rings)-1)*n+i for i in range(n))]
    return mesh(name, [v for r in rings for v in r], faces, mat)


def box(name, center, size, mat):
    x, y, z = center
    a, b, c = [v/2 for v in size]
    return mesh(name, [(x+dx*a, y+dy*b, z+dz*c)
                      for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                                       (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]],
                [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], mat)


def join(name, obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    obs[0].name = P+name
    return obs[0]


def rod(name, a, b, r, mat):
    a, b = Vector(a), Vector(b)
    axis = (b-a).normalized()
    u = axis.cross(Vector((1,0,0)))
    if u.length < .1:
        u = axis.cross(Vector((0,1,0)))
    u.normalize()
    v = axis.cross(u)
    return loft(name, [[tuple(c+r*(math.cos(i*math.tau/6)*u+math.sin(i*math.tau/6)*v))
                        for i in range(6)] for c in [a,b]], mat)


def build_base():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint", (.40,.41,.42))
    dark = material("Trim", (.035,.041,.048))
    rubber = material("Rubber", (.022,.025,.03))
    chrome = material("Chrome", (.68,.71,.73), .3)
    white = material("Headlight", (.84,.89,.91), .3)
    red = material("Taillight", (.65,.018,.026))
    # Photo b: roof ~45% of projected length; wheelbase ~61%.
    # Photo c: grille wider at top; lamps rise towards the outer corners.
    stations = {-2.50,-2.35,-2.12,-1.12,-.9,-.45,0,.65,1.1,1.62,2.12,2.35,2.50}
    for cy in [-1.5175,1.5175]:
        stations.update(cy+.395*math.cos(i*math.pi/12) for i in range(13))
    rings = []
    for y in sorted(stations):
        flare = max(math.exp(-((y-c)/.52)**2) for c in [-1.5175,1.5175])
        w = .902+.0335*flare
        if abs(y)>2.12:
            w -= .09*(abs(y)-2.12)/.38
        top = .98 if -1.12<y<1.62 else (.98-.10*max(0,(-y-1.12)/1.38) if y<0 else .98-.055*(y-1.62)/.88)
        low = .26
        for cy in [-1.5175,1.5175]:
            d = abs(y-cy)
            if d < .395:
                low = max(low,.35+math.sqrt(max(0,.395**2-d*d)))
        rings.append([(-.69,y,.26),(-w,y,low),(-w,y,max(low+.025,top-.14)),
                      (-w*.94,y,top),(0,y,top+.014),(w*.94,y,top),
                      (w,y,max(low+.025,top-.14)),(w,y,low),(.69,y,.26)])
    body = [loft("Body", rings, paint)]
    cabin = []
    for y,h in [(-1.12,.98),(-.46,1.43),(.10,1.473),(.72,1.45),(1.10,1.32),(1.62,.98)]:
        w = .86-.31*(h-.98)
        cabin.append([(-.86,y,.98),(.86,y,.98),(w,y,h),(-w,y,h)])
    body.append(loft("Cabin", cabin, paint))
    for s in [-1,1]:
        # Strong shoulder and lower sill trim, door handles.
        body.append(rod("Shoulder",(s*.91,-1.05,.88),(s*.91,1.4,.88),.012,chrome))
        body.append(rod("Sill",(s*.91,-1.10,.37),(s*.91,1.12,.37),.009,chrome))
        for y in [-.23,.89]:
            body.append(box("Handle",(s*.912,y,.917),(.025,.17,.027),chrome))
        for y in [.09,1.14]:
            body.append(rod("DoorSeam",(s*.909,y,.42),(s*.909,y,.91),.004,dark))
        # Faceted raised wheelarch lips follow the actual body cut-out.
        for cy in [-1.5175,1.5175]:
            for i in range(12):
                a,b = i*math.pi/12,(i+1)*math.pi/12
                body.append(mesh("ArchLip",[
                    (s*.936,cy+.395*math.cos(a),.35+.395*math.sin(a)),
                    (s*.936,cy+.395*math.cos(b),.35+.395*math.sin(b)),
                    (s*.930,cy+.44*math.cos(b),.35+.44*math.sin(b)),
                    (s*.930,cy+.44*math.cos(a),.35+.44*math.sin(a))],[(0,1,2,3)],paint))
    join("Body", body)
    for s in [-1,1]:
        for index,y in enumerate([-1.5175,1.5175]):
            wheel = loft("Wheel", [[(s*x,y+r*math.sin(i*math.tau/24),.35+r*math.cos(i*math.tau/24))
                                    for i in range(24)]
                                   for x,r in [(.724,.30),(.755,.35),(.909,.35),(.925,.30)]], rubber)
            hub = loft("Hub", [[(s*x,y+.245*math.sin(i*math.tau/20),.35+.245*math.cos(i*math.tau/20))
                                for i in range(20)] for x in [.923,.929]], chrome)
            parts = [wheel,hub]
            for a in [i*math.tau/5 for i in range(5)]:
                parts.append(rod("Spoke",(s*.924,y+.075*math.sin(a),.35+.075*math.cos(a)),
                                 (s*.924,y+.226*math.sin(a+.20),.35+.226*math.cos(a+.20)),.009,dark))
            join("Wheel%s%d"%("L" if s<0 else "R",index), parts)
    bumpers = []
    for sign in [-1,1]:
        bumpers.append(box("Bumper",(0,sign*2.455,.40),(1.66,.169,.25),paint))
        bumpers.append(box("LowerIntake",(0,sign*2.536,.395),(1.32,.006,.085),dark))
        for s in [-1,1]:
            bumpers.append(box("Foglamp",(s*.68,sign*2.539,.41),(.18,.001,.048),white))
    join("Bumpers", bumpers)
    lamps = []
    for s in [-1,1]:
        lamps.append(mesh("Headlamp",[(s*.47,-2.518,.66),(s*.83,-2.518,.69),
                                      (s*.89,-2.30,.88),(s*.78,-2.518,.875),
                                      (s*.60,-2.518,.81)],
                          [(0,1,3,4),(1,2,3)],white))
    join("Headlamps",lamps)
    lamps = []
    for s in [-1,1]:
        lamps.append(mesh("Tail",[(s*.49,2.522,.60),(s*.85,2.522,.62),
                                  (s*.85,2.522,.85),(s*.70,2.522,.925),
                                  (s*.52,2.522,.85)],[(0,1,2,3,4)],red))
        lamps.append(mesh("TailClear",[(s*.51,2.528,.70),(s*.85,2.528,.72),
                                       (s*.85,2.528,.79),(s*.52,2.528,.78)],
                          [(0,1,2,3)],white))
    join("Taillamps",lamps)
    grille = [mesh("GrilleFrame",[(-.47,-2.527,.86),(.47,-2.527,.86),
                                   (.37,-2.535,.61),(-.37,-2.535,.61)],[(0,1,2,3)],chrome),
              mesh("GrilleDark",[(-.431,-2.531,.835),(.431,-2.531,.835),
                                  (.345,-2.538,.635),(-.345,-2.538,.635)],[(0,1,2,3)],dark)]
    for z in [.665,.714,.763,.812]:
        w = .345+(z-.635)*.43
        grille.append(rod("Slat",(-w,-2.539,z),(w,-2.539,z),.007,chrome))
    grille.append(rod("GrilleCenter",(0,-2.539,.636),(0,-2.532,.842),.008,chrome))
    center = Vector((0,-2.33,1.006))
    grille.append(rod("StarStem",(0,-2.33,.904),(0,-2.33,.953),.009,chrome))
    for i in range(24):
        a,b = i*math.tau/24,(i+1)*math.tau/24
        grille.append(rod("StarRing",center+Vector((.052*math.sin(a),0,.052*math.cos(a))),
                          center+Vector((.052*math.sin(b),0,.052*math.cos(b))),.005,chrome))
    for a in [0,math.tau/3,2*math.tau/3]:
        grille.append(rod("StarSpoke",center,center+Vector((.05*math.sin(a),0,.05*math.cos(a))),.006,chrome))
    grille.append(rod("BootTrim",(-.52,2.523,.84),(.52,2.523,.84),.012,chrome))
    join("Grille",grille)
    join("Plates",[
        box("FrontPlate",(0,-2.538,.525),(.49,.003,.105),material("FrontPlate",(.86,.88,.83))),
        box("RearPlate",(0,2.527,.735),(.49,.006,.11),material("RearPlate",(.88,.66,.09)))])
    mirrors = []
    for s in [-1,1]:
        mirrors.append(box("Mirror",(s*.869,-.92,1.066),(.127,.21,.105),paint))
        mirrors.append(box("MirrorGlass",(s*.869,-.812,1.066),(.105,.008,.078),chrome))
    join("Mirrors",mirrors)
    bpy.context.view_layer.update()


def glazing():
    glass = material("Glass",(.09,.19,.25),.26)
    panels = []
    def panel(name, points, offset):
        panels.append(mesh(name,[tuple(Vector(v)+offset) for v in points],
                           [tuple(range(len(points)))],glass))
    # All source points lie on the cabin planes. Offset is exactly 16 mm.
    front_normal = Vector((0,-.45,.66)).normalized()*.016
    def frontpoint(x,t):
        return (x,-1.12+.66*t,.98+.45*t)
    panel("Windscreen",[frontpoint(-.797,.07),frontpoint(.797,.07),
                         frontpoint(.694,.94),frontpoint(-.694,.94)],front_normal)
    rear_normal = Vector((0,.34,.52)).normalized()*.016
    def rearpoint(x,t):
        return (x,1.62-.52*t,.98+.34*t)
    panel("RearWindow",[rearpoint(-.78,.10),rearpoint(-.706,.93),
                         rearpoint(.706,.93),rearpoint(.78,.10)],rear_normal)
    for s in [-1,1]:
        normal = Vector((s,0,.31)).normalized()*.016
        for name,yz in [
            ("FrontDoorWindow",[(-1.015,1.025),(-.43,1.407),(-.055,1.435),(-.055,1.025)]),
            ("RearDoorWindow",[(.025,1.025),(.025,1.438),(.70,1.425),(1.08,1.295),(1.08,1.025)]),
            ("QuarterWindow",[(1.145,1.025),(1.145,1.265),(1.51,1.025)])]:
            panel(name,[(s*(.86-.31*(z-.98)),y,z) for y,z in yz],normal)
    join("Glazing",panels)
    bpy.context.view_layer.update()


def capture_previews(folder):
    """Large Workbench diagnostic images, never the pakset sprite views."""
    os.makedirs(folder,exist_ok=True)
    scene = bpy.context.scene
    old_camera = scene.camera
    camera_data = bpy.data.cameras.new(P+"EvidenceCamera")
    camera = bpy.data.objects.new(P+"EvidenceCamera",camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera_data.type = next(i.identifier for i in camera_data.bl_rna.properties["type"].enum_items
                            if i.identifier.startswith("ORTHO"))
    camera_data.ortho_scale = 5.65
    scene.render.resolution_x = 850
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    shading = scene.display.shading
    shading.color_type = next(i.identifier for i in shading.bl_rna.properties["color_type"].enum_items
                              if i.identifier.startswith("MATERIAL"))
    shading.light = next(i.identifier for i in shading.bl_rna.properties["light"].enum_items
                         if i.identifier.startswith("STUDIO"))
    shading.show_shadows = True
    shading.show_cavity = True
    shading.background_type = next(i.identifier for i in shading.bl_rna.properties["background_type"].enum_items
                                   if i.identifier.startswith("WORLD"))
    for name,direction in [("front",(0,-1,.12)),("front-quarter",(1,-2,.65)),
                           ("side",(1,0,.12)),("rear-quarter",(1,2,.75))]:
        target = Vector((0,0,.735))
        camera.location = target+Vector(direction).normalized()*10
        camera.rotation_euler = (target-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath = os.path.join(folder,"mercedes-w221-"+name+".png")
        bpy.ops.render.render(write_still=True)
    scene.camera = old_camera
    bpy.data.objects.remove(camera,do_unlink=True)
    bpy.data.cameras.remove(camera_data)


def export_checked(folder):
    os.makedirs(folder,exist_ok=True)
    master = os.path.join(folder,"mercedes-w221.blend")
    dae = os.path.join(folder,"mercedes-w221.dae")
    colorfile = os.path.join(os.path.dirname(folder),"mercedes-w221-colours.json")
    if any(os.path.exists(p) for p in [master,dae,colorfile]):
        raise RuntimeError("Refusing to overwrite existing asset")
    scene = bpy.context.scene
    models = [o for o in scene.objects if o.type=="MESH" and o.name.startswith(P)]
    assert len(models)==12
    bpy.ops.object.select_all(action="DESELECT")
    for o in models:
        o.select_set(True)
    bpy.context.view_layer.objects.active = models[0]
    bpy.ops.wm.save_as_mainfile(filepath=master)
    copies = []
    factor = Matrix.Diagonal((.70942,.56754,.70942,1))
    for o in models:
        c = o.copy()
        c.data = o.data.copy()
        c.name = o.name+"Export"
        scene.collection.objects.link(c)
        c.data.transform(factor@o.matrix_world)
        c.matrix_world = Matrix.Identity(4)
        copies.append(c)
    bpy.ops.object.select_all(action="DESELECT")
    for c in copies:
        c.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.wm.collada_export(filepath=dae,selected=True,check_existing=False,
                             apply_modifiers=True,include_animations=False)
    for c in copies:
        bpy.data.objects.remove(c,do_unlink=True)
    before = set(scene.objects)
    bpy.ops.wm.collada_import(filepath=dae)
    imported = [o for o in scene.objects if o not in before and o.type=="MESH"]
    bpy.context.view_layer.update()
    points = [o.matrix_world@Vector(v) for o in imported for v in o.bound_box]
    low = [min(v[i] for v in points) for i in range(3)]
    high = [max(v[i] for v in points) for i in range(3)]
    bbox = [high[i]-low[i] for i in range(3)]
    body = next(o for o in imported if "Body" in o.name)
    bodypoints = [body.matrix_world@Vector(v) for v in body.bound_box]
    bx = max(abs(v.x) for v in bodypoints)
    wheels = [o for o in imported if "Wheel" in o.name]
    overlap = [min(abs((o.matrix_world@Vector(v)).x) for v in o.bound_box)<bx for o in wheels]
    result = {"objects":len(imported),"bbox":bbox,"min":low,"max":high,
              "all_four_wheels_overlap_body":len(overlap)==4 and all(overlap),
              "master":master,"dae":dae,"colours":colorfile}
    assert len(imported)==12 and all(overlap) and len(overlap)==4
    assert 1.31<bbox[0]<1.35 and 2.87<bbox[1]<2.90 and 1.04<bbox[2]<1.06
    for o in list(scene.objects):
        if o not in before:
            bpy.data.objects.remove(o,do_unlink=True)
    with open(colorfile,"w") as f:
        json.dump([["black",[.05,.05,.06]],["silver",[.64,.66,.67]],
                   ["grey",[.40,.41,.42]],["white",[.86,.86,.82]]],f,indent=2)
        f.write("\n")
    print(json.dumps(result,indent=2))
    return result
