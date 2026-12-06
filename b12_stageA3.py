# b12_stageA3.py -- extend the frame curve to the front frames (2.81).
#
# Blender 2.81 headless. Moves Cube_003 top verts with z>0.8 and Y<-1.55
# onto curve(y)-0.02 (driver zone already correct; rear untouched).
# Verifies, exports ONLY Cube_003 to scratch .dae, QUITS WITHOUT SAVING.
#
# Curve stations (Y, topZ), photo-estimated +/-0.05 units:
STATIONS = ((2.07, 1.20), (1.87, 1.20), (1.33, 1.24), (0.09, 1.25),
            (-1.16, 1.24), (-1.71, 1.18), (-2.5, 1.10), (-3.5, 1.02),
            (-4.31, 0.98), (-4.51, 0.98))
#
# Invocation:
#   blender281.exe -b <b12.blend> -P b12_stageA3.py -- <out.dae>

import bpy
import json
import os
import sys
from mathutils import Vector


def fail(msg):
    print("STAGEA3_ERROR: " + msg)
    sys.exit(2)


def curve(y):
    if y >= STATIONS[0][0]:
        return STATIONS[0][1]
    for (y1, z1), (y0, z0) in zip(STATIONS, STATIONS[1:]):
        if y0 <= y <= y1:
            f = (y - y0) / (y1 - y0) if y1 != y0 else 0.0
            return z0 + f * (z1 - z0)
    return STATIONS[-1][1]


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
        if w.z > 0.8 and w.y < -1.55:
            v.co = inv @ Vector((w.x, w.y, curve(w.y) - 0.02))
            moved.add(v.index)
    rep["moved"] = len(moved)
    if not moved:
        fail("no verts matched; thresholds wrong for this mesh")
    bpy.context.view_layer.update()

    worst = 0.0
    for v in o.data.vertices:
        if v.index not in moved:
            continue
        w = o.matrix_world @ v.co
        worst = max(worst, abs(w.z - (curve(w.y) - 0.02)))
    rep["topdev"] = round(worst, 4)
    if worst > 0.03:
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
    print("STAGEA3_JSON " + json.dumps(rep, sort_keys=True))
    print("STAGEA3_OK " + out + " (blend NOT saved)")


main()
