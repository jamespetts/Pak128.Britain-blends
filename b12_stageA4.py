# b12_stageA4.py -- lower Cube_003 driver-zone top under the valance (2.81).
#
# Blender 2.81 headless. The frame-curve pass raised green frame sides over
# the drivers into a slab; the frames must tuck UNDER the valance band
# instead. Moves Cube_003 verts with Y in [-1.71,1.87] and z>1.05 down to
# z=1.0 (below Cylinder_022's span, hidden). Verifies, exports ONLY Cube_003
# to scratch .dae, QUITS WITHOUT SAVING.
#
# Invocation:
#   blender281.exe -b <b12.blend> -P b12_stageA4.py -- <out.dae>

import bpy
import json
import os
import sys
from mathutils import Vector

Y0, Y1, ZFROM, ZTO = -1.71, 1.87, 1.05, 1.0


def fail(msg):
    print("STAGEA4_ERROR: " + msg)
    sys.exit(2)


def main():
    a = list(sys.argv)
    if "--" not in a:
        fail("need <out.dae>")
    r = a[len(a) - a[::-1].index("--"):]
    if len(r) != 1 or not r[0].lower().endswith(".dae"):
        fail("need exactly <out.dae>")
    out = r[0]
    if not os.path.isabs(out):
        fail("output must be absolute: " + out)
    obs = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    if "Cube_003" not in obs:
        fail("Cube_003 missing")
    rep = {}
    before = {}
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        ws = [o.matrix_world @ v.co for v in o.data.vertices]
        before[o.name] = (min(w.z for w in ws), max(w.z for w in ws),
                          len(ws))

    o = obs["Cube_003"]
    inv = o.matrix_world.inverted()
    moved = set()
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        if Y0 <= w.y <= Y1 and w.z > ZFROM:
            v.co = inv @ Vector((w.x, w.y, ZTO))
            moved.add(v.index)
    rep["moved"] = len(moved)
    if not moved:
        fail("no verts matched")
    bpy.context.view_layer.update()

    worst = 0.0
    for v in o.data.vertices:
        if v.index not in moved:
            continue
        w = o.matrix_world @ v.co
        worst = max(worst, abs(w.z - ZTO))
    rep["topdev"] = round(worst, 4)
    if worst > 0.005:
        fail("top deviation %.4f" % worst)
    for n, b in before.items():
        if n == "Cube_003":
            continue
        o2 = bpy.data.objects[n]
        ws = [o2.matrix_world @ v.co for v in o2.data.vertices]
        blo = (min(w.z for w in ws), max(w.z for w in ws))
        if abs(blo[0] - b[0]) > 1e-6 or abs(blo[1] - b[1]) > 1e-6:
            fail("untouched object changed: " + n)
    rep["untouched_ok"] = True

    for oo in list(bpy.data.objects):
        if oo.type == "MESH" and oo.name != "Cube_003":
            bpy.data.objects.remove(oo, do_unlink=True)
    bpy.ops.wm.collada_export(filepath=out)
    if not os.path.isfile(out):
        fail("export produced no file: " + out)
    print("STAGEA4_JSON " + json.dumps(rep, sort_keys=True))
    print("STAGEA4_OK " + out + " (blend NOT saved)")


main()
