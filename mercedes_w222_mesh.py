"""W222 geometry from citycars/references/mercedes-w222 photographs.

Metres, front -Y. Uses the shared low-level mesh primitives from the W221 tool;
all body stations, cabin profile, glazing and lamps below are W222-specific.
"""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector, Matrix
import mercedes_w221_mesh as primitives

P = "MercedesSClassW222"
primitives.P = P
material = primitives.material
mesh = primitives.mesh
loft = primitives.loft
box = primitives.box
join = primitives.join
rod = primitives.rod


def build_base():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint", (.40,.41,.42))
    dark = material("Trim", (.025,.032,.04))
    rubber = material("Rubber", (.018,.022,.027))
    chrome = material("Chrome", (.70,.73,.75), .3)
    white = material("Headlight", (.86,.92,.96), .25)
    red = material("Taillight", (.65,.015,.025))
    # Photo d: roof around half the full length; smoothly curved upper profile.
    # Photos a/b: smooth fenders rather than the W221's strongly raised arches.
    # Photo c: rear screen ends ahead of a distinct, short horizontal boot lid.
    centers = [-1.55,1.485]
    stations = {-2.558,-2.43,-2.20,-1.95,-1.03,-.43,.15,.72,1.15,1.72,2.16,2.40,2.558}
    for cy in centers:
        stations.update(cy+.382*math.cos(i*math.pi/16) for i in range(17))
    rings = []
    for y in sorted(stations):
        w = .9495
        if abs(y)>2.16:
            w -= .12*((abs(y)-2.16)/.398)**1.3
        top = 1.035+.025*(y+1.03)/2.75
        if y < -1.03:
            top = 1.035-.15*((-y-1.03)/1.528)
        if y > 1.72:
            top = 1.06-.115*((y-1.72)/.838)
        low = .24
        for cy in centers:
            d = abs(y-cy)
            if d < .382:
                low = max(low,.35+math.sqrt(max(0,.382**2-d*d)))
        rings.append([(-.69,y,.24),(-w*.96,y,low),(-w,y,max(low+.02,top-.16)),
                      (-w*.95,y,top-.015),(0,y,top+.008),(w*.95,y,top-.015),
                      (w,y,max(low+.02,top-.16)),(w*.96,y,low),(.69,y,.24)])
    parts = [loft("Body",rings,paint)]
    cabin = []
    for y,h in [(-1.03,1.035),(-.43,1.43),(.15,1.476),(.72,1.455),
                (1.15,1.335),(1.72,1.065)]:
        w = .88-.32*(h-1.035)
        cabin.append([(-.88,y,1.025),(.88,y,1.025),(w,y,h),
                      (0,y,h+.020),(-w,y,h)])
    parts.append(loft("Cabin",cabin,paint))
    for s in [-1,1]:
        parts.append(rod("Shoulder",(s*.943,-1.08,.917),(s*.943,1.70,.96),.009,paint))
        parts.append(rod("Sill",(s*.922,-1.09,.315),(s*.922,1.10,.315),.008,chrome))
        for y in [-.20,.95]:
            parts.append(box("DoorHandle",(s*.947,y,.982),(.006,.18,.022),chrome))
        for y in [.10,1.12]:
            parts.append(rod("DoorSeam",(s*.949,y,.42),(s*.949,y,.98),.003,dark))
    join("Body",parts)
    for s in [-1,1]:
        for i,y in enumerate(centers):
            wheel = loft("Tyre",[[(s*x,y+r*math.sin(a*math.tau/24),
                                   .35+r*math.cos(a*math.tau/24)) for a in range(24)]
                                for x,r in [(.735,.30),(.76,.35),(.922,.35),(.937,.30)]],rubber)
            hub = loft("Alloy",[[(s*x,y+.255*math.sin(a*math.tau/24),
                                  .35+.255*math.cos(a*math.tau/24)) for a in range(24)]
                               for x in [.937,.940]],chrome)
            bits = [wheel,hub]
            for a in [n*math.tau/10 for n in range(10)]:
                bits.append(rod("SpokeGap",(s*.941,y+.085*math.sin(a),.35+.085*math.cos(a)),
                                (s*.941,y+.235*math.sin(a+.1),.35+.235*math.cos(a+.1)),.010,dark))
            join("Wheel%s%d"%("L" if s<0 else "R",i),bits)
    bumpers = []
    for sign in [-1,1]:
        bumpers.append(box("Bumper",(0,sign*2.48,.40),(1.62,.154,.25),paint))
        bumpers.append(box("Intake",(0,sign*2.558,.405),(1.33,.001,.09),dark))
        bumpers.append(rod("BumperChrome",(-.70,sign*2.558,.335),(.70,sign*2.558,.335),.009,chrome))
    join("Bumpers",bumpers)
    lamps = []
    for s in [-1,1]:
        points = [(s*.50,-2.561,.71),(s*.83,-2.561,.73),(s*.90,-2.32,.885),
                  (s*.76,-2.535,.873),(s*.49,-2.561,.825)]
        lamps.append(mesh("Headlamp",points,[(0,1,3,4),(1,2,3)],white))
        lamps.append(rod("LED",(s*.52,-2.564,.812),(s*.79,-2.564,.849),.012,white))
    join("Headlamps",lamps)
    lamps = []
    for s in [-1,1]:
        lamps.append(mesh("Taillamp",[(s*.47,2.563,.72),(s*.84,2.563,.74),
                                     (s*.915,2.32,.91),(s*.76,2.555,.92),
                                     (s*.50,2.563,.875)],[(0,1,3,4),(1,2,3)],red))
        for z in [.774,.818]:
            lamps.append(rod("TailLED",(s*.52,2.566,z),(s*.82,2.566,z+.018),.008,red))
    join("Taillamps",lamps)
    grille = [mesh("GrilleFrame",[(-.49,-2.562,.884),(.49,-2.562,.884),
                                  (.405,-2.565,.595),(-.405,-2.565,.595)],[(0,1,2,3)],chrome),
              mesh("GrilleInset",[(-.451,-2.568,.858),(.451,-2.568,.858),
                                  (.375,-2.568,.619),(-.375,-2.568,.619)],[(0,1,2,3)],dark)]
    for z in [.648,.711,.774,.837]:
        w = .375+(z-.619)*.32
        grille.append(rod("Slat",(-w,-2.572,z),(w,-2.572,z),.008,chrome))
    grille.append(rod("GrilleCenter",(0,-2.575,.62),(0,-2.575,.86),.009,chrome))
    center = Vector((0,-2.31,1.019))
    grille.append(rod("StarStem",(0,-2.31,.925),(0,-2.31,.965),.009,chrome))
    for i in range(24):
        a,b = i*math.tau/24,(i+1)*math.tau/24
        grille.append(rod("StarRing",center+Vector((.054*math.sin(a),0,.054*math.cos(a))),
                          center+Vector((.054*math.sin(b),0,.054*math.cos(b))),.005,chrome))
    for a in [0,math.tau/3,2*math.tau/3]:
        grille.append(rod("StarPoint",center,center+Vector((.052*math.sin(a),0,.052*math.cos(a))),.006,chrome))
    grille.append(rod("BootChrome",(-.51,2.568,.885),(.51,2.568,.885),.010,chrome))
    join("Grille",grille)
    join("Plates",[box("FrontPlate",(0,-2.573,.535),(.49,.004,.103),material("FrontPlate",(.87,.89,.84))),
                   box("RearPlate",(0,2.572,.787),(.49,.004,.106),material("RearPlate",(.88,.67,.09)))])
    mirrors = []
    for s in [-1,1]:
        mirrors.append(box("Mirror",(s*.885,-.89,1.097),(.126,.20,.09),paint))
        mirrors.append(box("MirrorGlass",(s*.885,-.787,1.097),(.105,.005,.065),chrome))
    join("Mirrors",mirrors)
    bpy.context.view_layer.update()


def glazing():
    """Each panel sits 16 mm outside its corresponding cabin surface."""
    glass = material("Glass",(.075,.17,.235),.25)
    panels = []
    for name,y0,y1,h0,h1 in [("Windscreen",-1.03,-.43,1.035,1.43),
                             ("RearWindow",1.72,1.15,1.065,1.335)]:
        normal = Vector((0, -(h1-h0) if y1>y0 else h1-h0,abs(y1-y0))).normalized()*.016
        verts = []
        for t in [.075,.94]:
            h = h0+(h1-h0)*t
            w = .88-.32*(h-1.035)
            for u in [-.94,0,.94]:
                source = Vector((w*u,y0+(y1-y0)*t,h+.02*(1-abs(u))))
                verts.append(tuple(source+normal))
        panels.append(mesh(name,verts,[(0,1,4,3),(1,2,5,4)],glass))
    for s in [-1,1]:
        normal = Vector((s,0,.32)).normalized()*.016
        for name,yz in [
            ("FrontDoorWindow",[(-.945,1.069),(-.418,1.405),(.045,1.441),(.045,1.069)]),
            ("RearDoorWindow",[(.12,1.069),(.12,1.443),(.705,1.428),(1.105,1.317),(1.105,1.069)]),
            ("QuarterWindow",[(1.17,1.079),(1.17,1.287),(1.59,1.079)])]:
            points = [tuple(Vector((s*(.88-.32*(z-1.035)),y,z))+normal) for y,z in yz]
            panels.append(mesh(name,points,[tuple(range(len(points)))],glass))
    join("Glazing",panels)
    bpy.context.view_layer.update()


def capture_evidence(folder):
    """Large diagnostic Workbench pictures, not the pakset render views."""
    os.makedirs(folder,exist_ok=True)
    scene = bpy.context.scene
    assert "WORKBENCH" in scene.render.engine
    data = bpy.data.cameras.new(P+"EvidenceCamera")
    camera = bpy.data.objects.new(P+"EvidenceCamera",data)
    scene.collection.objects.link(camera)
    old_camera = scene.camera
    scene.camera = camera
    data.type = next(i.identifier for i in data.bl_rna.properties["type"].enum_items
                     if i.identifier.startswith("ORTHO"))
    data.ortho_scale = 5.8
    scene.render.resolution_x = 850
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    shading = scene.display.shading
    shading.color_type = next(i.identifier for i in shading.bl_rna.properties["color_type"].enum_items
                              if i.identifier.startswith("MATERIAL"))
    shading.light = next(i.identifier for i in shading.bl_rna.properties["light"].enum_items
                         if i.identifier.startswith("STUDIO"))
    shading.show_cavity = True
    for name,direction in [("front",(0,-1,.12)),("front-quarter",(-1.5,-2,.75)),
                           ("side",(1,0,.12)),("rear-quarter",(1,2,.75))]:
        target = Vector((0,0,.748))
        camera.location = target+Vector(direction).normalized()*10
        camera.rotation_euler = (target-camera.location).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath = os.path.join(folder,"mercedes-w222-"+name+".png")
        bpy.ops.render.render(write_still=True)
    scene.camera = old_camera
    bpy.data.objects.remove(camera,do_unlink=True)
    bpy.data.cameras.remove(data)


def export_checked(folder):
    master = os.path.join(folder,"mercedes-w222.blend")
    dae = os.path.join(folder,"mercedes-w222.dae")
    colorfile = os.path.join(os.path.dirname(folder),"mercedes-w222-colours.json")
    assert not any(os.path.exists(p) for p in [master,dae,colorfile]), "Asset already exists"
    models = [o for o in bpy.context.scene.objects if o.type=="MESH" and o.name.startswith(P)]
    assert len(models)==12
    for o in models:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(o.data)
        bm.free()
    bpy.context.scene.unit_settings.scale_length = 1
    bpy.ops.wm.save_as_mainfile(filepath=master)
    copies = []
    factor = Matrix.Diagonal((.70942,.56754,.70942,1))
    for o in models:
        c = o.copy()
        c.data = o.data.copy()
        c.name = o.name+"Export"
        bpy.context.scene.collection.objects.link(c)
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
    before = set(bpy.context.scene.objects)
    bpy.ops.wm.collada_import(filepath=dae)
    imported = [o for o in bpy.context.scene.objects if o not in before and o.type=="MESH"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world@Vector(v) for o in imported for v in o.bound_box]
    lo = [min(v[i] for v in pts) for i in range(3)]
    hi = [max(v[i] for v in pts) for i in range(3)]
    bbox = [hi[i]-lo[i] for i in range(3)]
    body = next(o for o in imported if "Body" in o.name)
    bx = max(abs((body.matrix_world@Vector(v)).x) for v in body.bound_box)
    wheels = [o for o in imported if "Wheel" in o.name]
    overlap = [min(abs((o.matrix_world@Vector(v)).x) for v in o.bound_box)<bx for o in wheels]
    result = dict(objects=len(imported),bbox=bbox,min=lo,max=hi,
                  all_four_wheels_overlap_body=len(overlap)==4 and all(overlap),
                  master=master,dae=dae,colours=colorfile)
    assert len(imported)==12 and len(wheels)==4 and all(overlap)
    assert 1.34<bbox[0]<1.36 and 2.89<bbox[1]<2.94 and 1.05<bbox[2]<1.08
    for o in list(bpy.context.scene.objects):
        if o not in before:
            bpy.data.objects.remove(o,do_unlink=True)
    with open(colorfile,"w") as f:
        json.dump([["black",[.05,.05,.06]],["silver",[.64,.66,.67]],
                   ["grey",[.40,.41,.42]],["white",[.86,.86,.82]]],f,indent=2)
        f.write("\n")
    print(json.dumps(result,indent=2))
    return result
