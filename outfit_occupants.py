import bpy
from mathutils import Matrix, Vector
from pathlib import Path


def install(prefix, seat, grip, boots, chairs, khaki=False, pegs=False, bike_x=0,
            knee_span=.179):
    palette = {
        "RiderLeather": (.16, .13, .067) if khaki else (.081, .040, .022),
        "RiderTweed": (.185, .155, .083) if khaki else (.085, .075, .057),
        "RiderHelmet": (.012, .011, .010),
        "RiderSkin": (.40, .237, .161),
        "RiderBoots": (.025, .018, .013),
        "RiderGauntlet": (.055, .033, .020),
        "PassengerCoat": (.18, .15, .08) if khaki else (.095, .080, .065),
        "PassengerSkin": (.43, .27, .19),
    }
    assert not any(name in bpy.data.materials for name in palette)
    selected = list(bpy.context.selected_objects)
    active = bpy.context.view_layer.objects.active
    mats = {}
    for name, rgb in palette.items():
        m = mats[name] = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (*rgb, 1)
        bsdf.inputs["Roughness"].default_value = .76
        m.diffuse_color = (*rgb, 1)

    parts = []

    def oval(name, point, radii, axis=None):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, location=point)
        ob = bpy.context.object
        ob.scale = radii
        if axis is not None:
            ob.rotation_euler = Vector(axis).to_track_quat("Z", "Y").to_euler()
        ob.data.materials.append(mats[name])
        parts.append(ob)

    def limb(name, a, b, width, depth=None):
        a, b = Vector(a), Vector(b)
        oval(name, (a + b) * .5, (width, depth or width, (b-a).length*.5 + width*.45), b-a)

    def finish(name):
        bpy.ops.object.select_all(action="DESELECT")
        for ob in parts:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]
        if len(parts) > 1:
            bpy.ops.object.join()
        ob = parts[0]
        ob.name = prefix + "_" + name
        if name.startswith("Rider"):
            ob.location.x += bike_x
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        parts.clear()

    sy, sz = seat
    gx, gy, gz = grip
    hip = (0, sy, sz+.062)
    shoulder = (0, sy-.208, 1.17)
    oval("RiderTweed", hip, (.153, .122, .075))
    limb("RiderLeather", hip, shoulder, .155, .105)
    oval("RiderLeather", shoulder, (.189, .104, .072))
    hy = shoulder[1]-.092
    oval("RiderLeather", (0, hy+.04, 1.22), (.060, .067, .055))
    oval("RiderSkin", (0, hy-.027, 1.273), (.076, .082, .080))
    oval("RiderHelmet", (0, hy+.01, 1.309), (.103, .114, .089))
    for sign, boot in zip((-1, 1), boots):
        bx, by, bz = boot
        elbow = (sign*.209, (shoulder[1]+gy)*.5+.055, min(gz-.050, 1.108))
        wrist = (sign*gx, gy+.023, gz+.008)
        limb("RiderLeather", (sign*.145, shoulder[1], shoulder[2]), elbow, .062)
        limb("RiderLeather", elbow, wrist, .053)
        oval("RiderGauntlet", (sign*gx, gy, gz+.008), (.053, .043, .036))
        knee = (sign*knee_span, sy-.285, sz-.178)
        ankle = (bx, by+.049, bz+.101)
        limb("RiderTweed", (sign*.111, sy, sz+.054), knee, .087)
        limb("RiderTweed", knee, ankle, .063)
        limb("RiderBoots", ankle, (bx, by+.037, bz+.047), .053)
        oval("RiderBoots", (bx, by, bz+.038), (.057, .114, .038))
    finish("Rider")

    if pegs:
        for bx, by, bz in boots:
            sign = 1 if bx > 0 else -1
            bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=.018, depth=.145,
                                              location=(bx-sign*.063, by+.036, bz-.015),
                                              rotation=(0, 1.57079632679, 0))
            bpy.context.object.data.materials.append(mats["RiderBoots"])
            parts.append(bpy.context.object)
        finish("RiderFootrests")

    for index, chair in enumerate(chairs):
        x, y, z, crown, factor = chair[:5]
        if len(chair) >= 6 and chair[5]:
            pad = chair[5]
            oval("PassengerCoat", (x,y,z-pad*.5), (.177,.142,pad*.53))
            finish("PassengerSeatPad")
        head_z = crown-.092*factor
        shoulder_z = head_z-.16*factor
        oval("PassengerCoat", (x, y, z+.067*factor), (.152*factor,.121*factor,.071*factor))
        limb("PassengerCoat", (x,y,z+.085*factor), (x,y+.012,shoulder_z),
             .154*factor, .091*factor)
        oval("PassengerSkin", (x,y-.009,head_z), (.081*factor,.091*factor,.092*factor))
        oval("PassengerCoat", (x,y+.011,head_z+.053*factor), (.084*factor,.094*factor,.049*factor))
        for sign in (-1, 1):
            side = x+sign*.087*factor
            knee = (side,y-.245*factor,z+.066*factor)
            foot = (side,y-.34*factor,chair[6] if len(chair) > 6 else z-.082*factor)
            limb("PassengerCoat", (side,y,z+.06*factor), knee, .061*factor)
            limb("PassengerCoat", knee, foot, .048*factor)
            elbow = (x+sign*.155*factor,y-.047*factor,z+.172*factor)
            hand = (x+sign*.071*factor,y-.165*factor,z+.135*factor)
            limb("PassengerCoat", (x+sign*.123*factor,y,shoulder_z), elbow, .052*factor)
            limb("PassengerCoat", elbow, hand, .043*factor)
            oval("PassengerSkin", hand, (.033*factor,.045*factor,.024*factor))
        finish("Passenger" if index == 0 else "PassengerChild")

    bpy.ops.object.select_all(action="DESELECT")
    for ob in selected:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = active
    print(prefix, palette)


def export_pak(prefix):
    path = Path(bpy.data.filepath).with_suffix(".dae")
    scale = Matrix.Diagonal((.70942, .56754, .70942, 1))
    states = []
    selected = list(bpy.context.selected_objects)
    active = bpy.context.view_layer.objects.active
    try:
        bpy.ops.object.select_all(action="DESELECT")
        for ob in bpy.context.scene.objects:
            if ob.type != "MESH" or not ob.name.startswith(prefix):
                continue
            original, world = ob.data, ob.matrix_world.copy()
            temporary = original.copy()
            states.append((ob, original, world, temporary))
            temporary.transform(scale @ world)
            ob.data = temporary
            ob.matrix_world = Matrix.Identity(4)
            ob.select_set(True)
        assert states
        bpy.context.view_layer.objects.active = states[0][0]
        bpy.context.view_layer.update()
        assert "FINISHED" in bpy.ops.wm.collada_export(filepath=str(path), selected=True,
                                                       check_existing=False, triangulate=True,
                                                       apply_modifiers=True)
    finally:
        for ob, original, world, temporary in states:
            ob.data = original
            ob.matrix_world = world
            ob.select_set(False)
            bpy.data.meshes.remove(temporary)
        for ob in selected:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = active
        bpy.context.view_layer.update()
    print(path, len(states))


def capture():
    p = Path(bpy.data.filepath)
    dest = p.parents[4] / "ai" / "temp" / "outfit-occupant-captures"
    dest.mkdir(parents=True, exist_ok=True)
    source = bpy.context.scene
    scene = bpy.data.scenes.new("Occupant inspection")
    for collection in source.collection.children:
        scene.collection.children.link(collection)
    for ob in source.collection.objects:
        scene.collection.objects.link(ob)
    camera = bpy.data.cameras.new("Occupant inspection")
    cam = bpy.data.objects.new("Occupant inspection", camera)
    scene.collection.objects.link(cam)
    scene.camera = cam
    try:
        scene.render.engine = "BLENDER_WORKBENCH"
        camera.type = "ORTHO"
        camera.ortho_scale = 2.95
        scene.render.resolution_x = 640
        scene.render.resolution_y = 480
        scene.render.resolution_percentage = 100
        scene.display.shading.color_type = "MATERIAL"
        scene.display.shading.show_cavity = True
        for name, direction in (("nearside",(1,0,.13)), ("front",(0,-1,.15)),
                                ("front-three-quarter",(1,-1,.37))):
            target = Vector((.40, 0, .70))
            cam.location = target + Vector(direction).normalized()*5
            cam.rotation_euler = (target-cam.location).to_track_quat("-Z","Y").to_euler()
            scene.render.filepath = str(dest / (p.stem + "-" + name + ".png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
            print(scene.render.filepath)
    finally:
        bpy.data.scenes.remove(scene)
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.cameras.remove(camera)
