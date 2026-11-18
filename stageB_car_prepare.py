# stageB_car_prepare.py -- import a pak-scale car .dae into the 2.79 base rig,
# place it, run the attachment check, and save the working copy.
#
# Tracked pipeline tooling (AGENTS.md hard rule 7). Pairs with car_builder.py in this
# folder and stageB_car_render.py. Run with Blender 2.79:
#   blender --background base.blend --python stageB_car_prepare.py -- \
#       <abs.dae> <abs-working.blend> <ObjectPrefix> <expected_object_count> [<hull>]
# <hull> defaults to <ObjectPrefix>_Hull. Pass "-" for vehicles with no single hull
# object (for example a motorcycle and sidecar outfit, which is two clusters joined
# by chassis tubes): the per-object hull check is then replaced by a connectivity
# check that every imported object's bounding box overlaps at least one other's.
# Placement is translate-only: front at y = -4.0, X centred, lowest Z = 0. The .dae
# must already be at pak scale; never scale in 2.79. See New/ai/graphics/ai-pipeline.md
# and geometry-pitfalls.md.

import bpy
import sys

OUT_FAIL = 1


def note(s):
    print("STAGEB " + s)


def world_bbox(ob):
    minx = miny = minz = 1e9
    maxx = maxy = maxz = -1e9
    for v in ob.data.vertices:
        w = ob.matrix_world * v.co
        minx = min(minx, w.x); maxx = max(maxx, w.x)
        miny = min(miny, w.y); maxy = max(maxy, w.y)
        minz = min(minz, w.z); maxz = max(maxz, w.z)
    return (minx, maxx, miny, maxy, minz, maxz)


argv = sys.argv
sep = argv.index("--")
DAE, BLEND, PREFIX, EXPECTED = argv[sep + 1], argv[sep + 2], argv[sep + 3], int(argv[sep + 4])
HULL = argv[sep + 5] if len(argv) > sep + 5 else PREFIX + "_Hull"

try:
    scene = bpy.context.scene
    for i in range(20):
        scene.layers[i] = (i in (0, 1, 2))

    for name in ("Camera", "Lamp.001", "Sphere"):
        ob = bpy.data.objects.get(name)
        if ob is not None:
            note("%s layer=%s" % (name, [i + 1 for i in range(20) if ob.layers[i]]))
            if ob.animation_data is not None:
                ob.animation_data_clear()
                note("ANIM_CLEAR %s" % name)
        else:
            note("MISSING %s" % name)

    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.render.use_antialiasing = True
    scene.render.antialiasing_samples = '11'

    print("OBJECTS_BEFORE", sorted(o.name for o in bpy.data.objects))
    bpy.ops.wm.collada_import(filepath=DAE)
    print("OBJECTS_AFTER", sorted(o.name for o in bpy.data.objects))

    imported = [o for o in bpy.data.objects if o.name.startswith(PREFIX)]
    note("IMPORTED %d" % len(imported))
    if len(imported) != EXPECTED:
        note("IMPORT_FAIL expected %d objects got %d" % (EXPECTED, len(imported)))
        sys.exit(OUT_FAIL)

    for ob in list(bpy.data.objects):
        if ob.name.startswith(PREFIX) or ob.name in ("Camera", "Lamp.001", "Sphere"):
            continue
        note("DELETE_STRANGER %s" % ob.name)
        bpy.data.objects.remove(ob, do_unlink=True)

    for ob in imported:
        ob.layers = [i == 0 for i in range(20)]
        for poly in ob.data.polygons:
            poly.use_smooth = False

    scene.update()
    scene.update()
    minx = miny = minz = 1e9
    maxx = maxy = maxz = -1e9
    for ob in imported:
        b = world_bbox(ob)
        minx = min(minx, b[0]); maxx = max(maxx, b[1])
        miny = min(miny, b[2]); maxy = max(maxy, b[3])
        minz = min(minz, b[4]); maxz = max(maxz, b[5])
    note("BBOX_IMPORTED x[%.4f..%.4f] y[%.4f..%.4f] z[%.4f..%.4f]"
         % (minx, maxx, miny, maxy, minz, maxz))

    dx = -(minx + maxx) / 2.0
    dy = -4.0 - miny
    dz = -minz
    for ob in imported:
        ob.location = (ob.location[0] + dx, ob.location[1] + dy, ob.location[2] + dz)
    scene.update()

    minx = miny = minz = 1e9
    maxx = maxy = maxz = -1e9
    hull = None
    for ob in imported:
        b = world_bbox(ob)
        if HULL != "-" and ob.name == HULL:
            hull = b
        minx = min(minx, b[0]); maxx = max(maxx, b[1])
        miny = min(miny, b[2]); maxy = max(maxy, b[3])
        minz = min(minz, b[4]); maxz = max(maxz, b[5])
    note("BBOX_PLACED x[%.4f..%.4f] y[%.4f..%.4f] z[%.4f..%.4f]"
         % (minx, maxx, miny, maxy, minz, maxz))
    if HULL == "-":
        note("ATTACH_MODE connectivity (no single hull)")
    elif hull is None:
        note("FAIL hull not found: %s" % HULL)
        sys.exit(OUT_FAIL)

    ok = True
    if abs(miny - (-4.0)) > 0.005:
        note("FAIL front not at -4.0: %.4f" % miny); ok = False
    if abs(minz) > 0.005:
        note("FAIL lowest not 0: %.4f" % minz); ok = False
    if abs((minx + maxx) / 2.0) > 0.005:
        note("FAIL x not centred: %.4f" % ((minx + maxx) / 2.0)); ok = False

    margin = 0.06
    if HULL == "-":
        boxes = [(ob.name, world_bbox(ob)) for ob in imported]
        for name, b in boxes:
            joins = 0
            for other, c in boxes:
                if other == name:
                    continue
                if (b[0] - margin <= c[1] and b[1] + margin >= c[0] and
                        b[2] - margin <= c[3] and b[3] + margin >= c[2] and
                        b[4] - margin <= c[5] and b[5] + margin >= c[4]):
                    joins += 1
            note("CONNECT %s %s" % (name, "OK" if joins else "FAIL isolated"))
            if not joins:
                ok = False
    else:
        for ob in imported:
            b = world_bbox(ob)
            attached = not (b[1] < hull[0] - margin or b[0] > hull[1] + margin or
                            b[3] < hull[2] - margin or b[2] > hull[3] + margin or
                            b[5] < hull[4] - margin or b[4] > hull[5] + margin)
            note("ATTACH %s %s" % (ob.name, "OK" if attached else "FAIL disjoint"))
            if not attached:
                ok = False

    if not ok:
        note("STAGEB_ABORT placement or attachment check failed; file NOT saved")
        sys.exit(OUT_FAIL)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    note("SAVED %s" % BLEND)
    print("STAGEB_PREPARE_OK")
except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(OUT_FAIL)
