# b12_build3.py -- Stage B for the frame-curve front pass: imports the
# Stage-A3 .dae (reshaped Cube_003) into the B12/3 working copies.
# Same mechanics and guards as b12_build.py (delete original, import,
# slot-contract material merge, layer 0, flat-shade, JSON log).
#
# Invocation:
#   blender.exe -b <b12.blend> -P b12_build3.py -- <stageA3.dae> <out.blend> [--inplace]

import bpy
import json
import os
import sys

REPLACE = ("Cube_003",)


def fail(msg):
    print("STAGEB3_ERROR: " + msg)
    sys.exit(2)


def script_args():
    a = list(sys.argv)
    if "--" in a:
        return a[len(a) - a[::-1].index("--"):]
    return []


def main():
    args = script_args()
    flags = [a for a in args if a in ("--inplace",)]
    rest = [a for a in args if a not in flags]
    inplace = "--inplace" in flags
    if len(rest) != 2:
        fail("need <stageA3.dae> <out.blend>")
    dae, out = rest
    if not os.path.isabs(dae) or not os.path.isabs(out):
        fail("paths must be absolute")
    if not dae.lower().endswith(".dae"):
        fail("refusing non-.dae input: " + dae)
    if not out.lower().endswith(".blend"):
        fail("refusing non-.blend output: " + out)
    if not os.path.isfile(dae):
        fail("dae not found: " + dae)
    src = bpy.data.filepath
    if (not inplace and os.path.normcase(os.path.abspath(out)) ==
            os.path.normcase(os.path.abspath(src))):
        fail("refusing to overwrite the source (pass --inplace): " + out)
    scn = bpy.context.scene
    scn.layers = [True] * len(scn.layers)
    scn.update()
    rep = {"deleted": [], "imported": [], "merged": []}

    EXPECTED = {
        "Cube_003": ["Black_001.009", "MainColour1.009", "Vermillion.009"],
    }
    before_mats = set(m.name for m in bpy.data.materials)
    for nm in REPLACE:
        ob = bpy.data.objects.get(nm)
        if ob is None:
            fail("original missing: " + nm)
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
        rep["deleted"].append(nm)
    scn.update()

    before = set(o.name for o in scn.objects)
    bpy.ops.wm.collada_import(filepath=dae)
    scn.update()
    for nm in REPLACE:
        ob = bpy.data.objects.get(nm)
        if ob is None or ob.type != "MESH":
            fail("import missing: " + nm)
        if ob.name in before:
            fail("name collision on import: " + nm)
        arr = [False] * 20
        arr[0] = True
        ob.layers = arr
        rep["imported"].append("%s npol=%d" % (nm, len(ob.data.polygons)))
    scn.update()

    for nm in REPLACE:
        ob = bpy.data.objects[nm]
        want = EXPECTED[nm]
        slots = list(ob.data.materials)
        if len(slots) != len(want):
            fail("slot count on %s: %d, want %d" % (nm, len(slots), len(want)))
        for i, m in enumerate(slots):
            canon = bpy.data.materials.get(want[i])
            if canon is None:
                fail("canonical material missing in target: " + want[i])
            if m is None or m.name == want[i]:
                continue
            ob.data.materials[i] = canon
            rep["merged"].append("%s->%s on %s" % (m.name, want[i], nm))
    for m in list(bpy.data.materials):
        if m.users == 0 and m.name not in before_mats:
            bpy.data.materials.remove(m)
    scn.update()

    nf = 0
    for o in scn.objects:
        if o.type != "MESH":
            continue
        for p in o.data.polygons:
            if p.use_smooth:
                p.use_smooth = False
                nf += 1
    rep["flattened"] = nf

    bpy.ops.wm.save_as_mainfile(filepath=out)
    if not os.path.isfile(out):
        fail("save produced no file: " + out)
    print("STAGEB3_JSON " + json.dumps(rep, sort_keys=True))
    print("STAGEB3_OK wrote " + out)


main()
