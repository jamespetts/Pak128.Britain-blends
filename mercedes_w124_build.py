"""Photograph-referenced W124 saloon geometry. Metres; front -Y."""
import bpy
import math
from mathutils import Vector

P = "Mercedes230E"


def material(suffix, rgb, roughness=.65):
    m = bpy.data.materials.get(P+suffix) or bpy.data.materials.new(P+suffix)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*rgb, 1)
    n.inputs["Roughness"].default_value = roughness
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
    x,y,z = center
    a,b,c = [v/2 for v in size]
    return mesh(name, [(x+dx*a,y+dy*b,z+dz*c)
                      for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                                       (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]],
                [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)


def join(name, obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    obs[0].name = P+name
    return obs[0]


def rod(name, a, b, r, mat):
    a,b = Vector(a),Vector(b)
    axis = (b-a).normalized()
    u = axis.cross(Vector((1,0,0)))
    if u.length < .1:
        u = axis.cross(Vector((0,1,0)))
    u.normalize()
    v = axis.cross(u)
    rings = [[tuple(c+r*(math.cos(i*math.tau/6)*u+math.sin(i*math.tau/6)*v))
              for i in range(6)] for c in [a,b]]
    return loft(name,rings,mat)


def build_base():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint",(.40,.41,.42))
    trim = material("Trim",(.095,.105,.115))
    rubber = material("Rubber",(.028,.032,.038))
    silver = material("Chrome",(.68,.70,.71),.35)
    white = material("Headlight",(.81,.85,.81))
    amber = material("Amber",(.85,.29,.025))
    red = material("Taillight",(.58,.025,.022))
    plate = material("Plate",(.85,.86,.79))
    yellow = material("RearPlate",(.88,.63,.075))
    # Photographs: straight bonnet, roof narrower than shoulders, distinct boot.
    # The front photo gives glass lower/upper widths approximately .95/.75
    # of shoulder width. Rear oblique gives roof termination ahead of rear axle.
    stations = sorted(set([-2.31,-2.20,-1.95,-1.76,-1.65,-1.4,-1.15,-1.04,
                           -.98,-.5,0,.5,1.04,1.15,1.4,1.65,1.76,1.95,2.20,2.31]))
    rings = []
    for y in stations:
        w = .87 if abs(y)<2.12 else .82
        top = .91 if y<-.98 else (.94 if y<1.47 else .91-(y-1.47)*.04)
        low = .24
        for wy in [-1.4,1.4]:
            d = abs(y-wy)
            if d < .36:
                low = max(low,.315+math.sqrt(.36**2-d*d))
        rings.append([(-.57,y,.24),(-w,y,low),(-w,y,max(low+.025,top-.11)),
                      (-w*.94,y,top),(w*.94,y,top),(w,y,max(low+.025,top-.11)),
                      (w,y,low),(.57,y,.24)])
    body = [loft("Body",rings,paint)]
    body.append(loft("Cabin",[
        [(-.81,-.98,.94),(.81,-.98,.94),(.68,-.43,1.40),(-.68,-.43,1.40)],
        [(-.81,.88,.94),(.81,.88,.94),(.68,.88,1.40),(-.68,.88,1.40)],
        [(-.81,1.47,.94),(.81,1.47,.94),(.68,.94,1.40),(-.68,.94,1.40)]],paint))
    body.append(loft("Roof",[
        [(-.68,-.43,1.40),(0,-.43,1.428),(.68,-.43,1.40)],
        [(-.68,.88,1.40),(0,.88,1.428),(.68,.88,1.40)],
        [(-.68,.94,1.40),(0,.94,1.417),(.68,.94,1.40)]],paint))
    # Side rubbing strips, four door handles and seams.
    for s in [-1,1]:
        for z in [.50,.525,.55]:
            body.append(box("RubbingRib",(s*.874,0,z),(.017,2.05,.014),trim))
        for y in [-.24,.78]:
            body.append(box("Handle",(s*.875,y,.87),(.018,.16,.032),trim))
        for y in [.02,1.00]:
            body.append(box("DoorSeam",(s*.873,y,.735),(.008,.012,.27),trim))
    join("Body",body)
    for s in [-1,1]:
        for y in [-1.4,1.4]:
            rings=[]
            for x,r in [(s*.675,.295),(s*.71,.315),(s*.862,.315),(s*.872,.275)]:
                rings.append([(x,y+r*math.sin(i*math.tau/20),.315+r*math.cos(i*math.tau/20))
                              for i in range(20)])
            wheel=loft("Wheel",rings,rubber)
            hub=loft("Hub",[
                [(s*x,y+.225*math.sin(i*math.tau/16),.315+.225*math.cos(i*math.tau/16))
                 for i in range(16)] for x in [.871,.879]],silver)
            join("Wheel%s_%s"%(s,y),[wheel,hub])
    bumpers=[]
    for y in [-2.265,2.265]:
        bumpers.append(box("Bumper",(0,y,.39),(1.70,.21,.22),trim))
        bumpers.append(box("BumperStrip",(0,y+(-.108 if y<0 else .108),.45),
                           (1.65,.012,.021),rubber))
    join("Bumpers",bumpers)
    lamps=[]
    for s in [-1,1]:
        lamps.append(box("Headlamp",(s*.59,-2.318,.725),(.42,.025,.23),white))
        lamps.append(box("Indicator",(s*.815,-2.315,.725),(.08,.03,.23),amber))
    join("Headlamps",lamps)
    lamps=[]
    for s in [-1,1]:
        lamps.append(box("Tail",(s*.625,2.319,.69),(.43,.025,.235),red))
        lamps.append(box("TailAmber",(s*.625,2.335,.765),(.43,.012,.048),amber))
        lamps.append(box("TailWhite",(s*.475,2.335,.713),(.13,.012,.042),white))
        for z in [.605,.65,.695,.74,.785]:
            lamps.append(box("TailRib",(s*.625,2.345,z),(.435,.016,.012),trim))
        lamps.append(box("TailWrap",(s*.837,2.22,.69),(.025,.23,.23),red))
    join("Taillamps",lamps)
    grille=[box("GrilleFrame",(0,-2.33,.735),(.71,.055,.35),silver),
            box("GrilleDark",(0,-2.362,.735),(.635,.014,.278),trim)]
    for z in [.625,.67,.715,.76,.805,.85]:
        grille.append(box("GrilleSlat",(0,-2.373,z),(.63,.012,.012),silver))
    grille.append(box("GrilleCenter",(0,-2.382,.735),(.018,.012,.28),silver))
    # Upright ring and three separate spokes, on a short bonnet pedestal.
    grille.append(rod("StarStem",(0,-2.18,.916),(0,-2.18,.956),.010,silver))
    center=Vector((0,-2.18,1.008))
    for i in range(24):
        a,b = i*math.tau/24,(i+1)*math.tau/24
        grille.append(rod("StarRing",center+Vector((.053*math.sin(a),0,.053*math.cos(a))),
                          center+Vector((.053*math.sin(b),0,.053*math.cos(b))),.005,silver))
    for a in [0,math.tau/3,2*math.tau/3]:
        grille.append(rod("StarSpoke",center,
                          center+Vector((.051*math.sin(a),0,.051*math.cos(a))),.005,silver))
    join("Grille",grille)
    join("Plates",[box("FrontPlate",(0,-2.375,.385),(.48,.012,.105),plate),
                   box("RearPlate",(0,2.339,.68),(.48,.012,.115),yellow)])
    mirrors=[]
    for s in [-1,1]:
        mirrors.append(box("Mirror",(s*.844,-.76,1.005),(.112,.23,.115),trim))
        mirrors.append(box("MirrorFace",(s*.844,-.638,1.005),(.09,.01,.085),silver))
    join("Mirrors",mirrors)
    bpy.context.view_layer.update()


def glazing():
    glass=material("Glass",(.11,.20,.25),.28)
    panels=[]
    def panel(name, points, offset):
        # Each panel remains a disconnected surface, 16 mm outside its body plane.
        panels.append(mesh(name,[tuple(Vector(v)+Vector(offset)) for v in points],
                           [tuple(range(len(points)))],glass))
    normal=Vector((0,-.46,.55)).normalized()*.016
    panel("Windscreen",[(-.747,-.928,.983),(.747,-.928,.983),
                         (.641,-.476,1.361),(-.641,-.476,1.361)],normal)
    normal=Vector((0,.46,.53)).normalized()*.016
    panel("RearWindow",[(-.746,1.412,.990),(-.635,.980,1.365),
                         (.635,.980,1.365),(.746,1.412,.990)],normal)
    def sx(z):
        return .81-.13*(z-.94)/.46
    for s in [-1,1]:
        off=Vector((s*.46,0,.13)).normalized()*.016
        for name, yz in [
            ("FrontSide",[(-.88,.986),(-.421,1.36),(.005,1.36),(.005,.986)]),
            ("RearSide",[(.075,.986),(.075,1.36),(.86,1.36),(1.30,.986)]),
        ]:
            panel(name,[(s*sx(z),y,z) for y,z in yz],off)
    join("Glazing",panels)
    bpy.context.view_layer.update()


def capture_previews(folder):
    """Workbench geometry evidence only; not the Blender 2.79 pakset renders."""
    import os
    os.makedirs(folder, exist_ok=True)
    scene=bpy.context.scene
    old_camera=scene.camera
    old_res=(scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)
    camera_data=bpy.data.cameras.new(P+"EvidenceCamera")
    camera=bpy.data.objects.new(P+"EvidenceCamera",camera_data)
    scene.collection.objects.link(camera)
    scene.camera=camera
    camera_data.type=next(i.identifier for i in camera_data.bl_rna.properties["type"].enum_items
                          if i.identifier.startswith("ORTHO"))
    camera_data.ortho_scale=5.55
    scene.render.resolution_x=700
    scene.render.resolution_y=550
    scene.render.resolution_percentage=100
    scene.display.shading.color_type=next(i.identifier for i in scene.display.shading.bl_rna.properties["color_type"].enum_items
                                          if i.identifier.startswith("MATERIAL"))
    for name,direction in [
        ("front",(0,-1,.12)),("front-quarter",(-1,-2,.85)),
        ("side",(1,0,.30)),("rear-quarter",(-1,2,.8))]:
        target=Vector((0,0,.71))
        camera.location=target+Vector(direction).normalized()*10
        camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=os.path.join(folder,"mercedes-w124-"+name+".png")
        bpy.ops.render.render(write_still=True)
    scene.camera=old_camera
    bpy.data.objects.remove(camera,do_unlink=True)
    bpy.data.cameras.remove(camera_data)
    scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=old_res


def export_checked(folder):
    import os
    import json
    from mathutils import Matrix
    os.makedirs(folder,exist_ok=True)
    master=os.path.join(folder,"mercedes-w124.blend")
    dae=os.path.join(folder,"mercedes-w124.dae")
    if os.path.exists(master) or os.path.exists(dae):
        raise RuntimeError("Refusing to overwrite an existing asset")
    scene=bpy.context.scene
    models=[o for o in scene.objects if o.type=="MESH" and o.name.startswith(P)]
    assert len(models)==12
    assert bpy.data.materials.get(P+"Paint") is not None
    bpy.ops.object.select_all(action="DESELECT")
    for o in models:
        o.select_set(True)
    bpy.context.view_layer.objects.active=models[0]
    bpy.ops.wm.save_as_mainfile(filepath=master)
    factor=Matrix.Diagonal((.70942,.56754,.70942,1))
    copies=[]
    for o in models:
        c=o.copy()
        c.data=o.data.copy()
        c.name=o.name+"Export"
        scene.collection.objects.link(c)
        c.data.transform(factor@o.matrix_world)
        c.matrix_world=Matrix.Identity(4)
        copies.append(c)
    bpy.ops.object.select_all(action="DESELECT")
    for c in copies:
        c.select_set(True)
    bpy.context.view_layer.objects.active=copies[0]
    bpy.ops.wm.collada_export(filepath=dae,selected=True,check_existing=False,
                             apply_modifiers=True,include_animations=False)
    for c in copies:
        bpy.data.objects.remove(c,do_unlink=True)
    before=set(scene.objects)
    bpy.ops.wm.collada_import(filepath=dae)
    imported=[o for o in scene.objects if o not in before and o.type=="MESH"]
    bpy.context.view_layer.update()
    points=[o.matrix_world@Vector(v) for o in imported for v in o.bound_box]
    lo=[min(v[i] for v in points) for i in range(3)]
    hi=[max(v[i] for v in points) for i in range(3)]
    bbox=[hi[i]-lo[i] for i in range(3)]
    body=next(o for o in imported if "Body" in o.name)
    bp=[body.matrix_world@Vector(v) for v in body.bound_box]
    bx=max(v.x for v in bp)
    overlaps=[]
    for o in imported:
        if "Wheel" in o.name:
            wp=[o.matrix_world@Vector(v) for v in o.bound_box]
            overlaps.append(min(abs(v.x) for v in wp)<bx)
    result={"objects":len(imported),"bbox":bbox,"min":lo,"max":hi,
            "all_four_wheels_overlap_body":len(overlaps)==4 and all(overlaps),
            "master":master,"dae":dae}
    assert result["objects"]==12 and result["all_four_wheels_overlap_body"]
    assert 1.20<bbox[0]<1.35 and 2.6<bbox[1]<2.8 and 1.0<bbox[2]<1.04
    for o in list(scene.objects):
        if o not in before:
            bpy.data.objects.remove(o,do_unlink=True)
    colors=[["black",[.05,.05,.06]],["silver",[.64,.66,.67]],
            ["blue",[.08,.13,.27]],["grey",[.40,.41,.42]]]
    colorfile=os.path.join(os.path.dirname(folder),"mercedes-w124-colours.json")
    with open(colorfile,"w") as f:
        json.dump(colors,f,indent=2)
        f.write("\n")
    result["colours"]=colorfile
    print(json.dumps(result,indent=2))
