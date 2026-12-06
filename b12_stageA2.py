# b12_stageA2.py -- frame/valance curve reshape in modern Blender (2.81).
#
# Blender 2.81 headless. Reshapes the running-plate top line to the curve
# measured from the 8578 rebuild photo (higher over the driving wheels,
# dipping toward the smokebox front): Cylinder_022 top edge follows the
# curve, Cube_003 (frames) top edge follows 0.02 below it. Exports ONLY the
# two objects to scratch .dae. QUITS WITHOUT SAVING.
#
# Curve stations (Y, topZ), photo-estimated +/-0.05 units:
STATIONS = ((2.07, 1.20), (1.87, 1.20), (1.33, 1.24), (0.09, 1.25),
            (-1.16, 1.24), (-1.71, 1.18), (-2.5, 1.10), (-3.5, 1.02),
            (-4.31, 0.98), (-4.51, 0.98))
#
# Invocation:
#   blender281.exe -b <b12.blend> -P b12_stageA2.py -- <out.dae>

import bpy
import json
import os
import sys
from mathutils import Vector


def fail(msg):
    print("STAGEA2_ERROR: " + msg)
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
    for n in ("Cube_003", "Cylinder_022"):
        if n not in obs:
            fail("object missing: " + n)
    rep = {}
    before = {}
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        ws = [o.matrix_world @ v.co for v in o.data.vertices]
        before[o.name] = (min(w.z for w in ws), max(w.z for w in ws),
                          len(ws))

    moved = {}
    o = obs["Cylinder_022"]
    inv = o.matrix_world.inverted()
    moved["Cylinder_022"] = set()
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        if w.z > 1.0:
            v.co = inv @ Vector((w.x, w.y, curve(w.y)))
            moved["Cylinder_022"].add(v.index)
    rep["c022_moved"] = len(moved["Cylinder_022"])

    o = obs["Cube_003"]
    inv = o.matrix_world.inverted()
    moved["Cube_003"] = set()
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        if w.z > 0.9:
            v.co = inv @ Vector((w.x, w.y, curve(w.y) - 0.02))
            moved["Cube_003"].add(v.index)
    rep["c003_moved"] = len(moved["Cube_003"])
    bpy.context.view_layer.update()

    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        if o.name in ("Cube_003", "Cylinder_022"):
            worst = 0.0
            for v in o.data.vertices:
                if v.index not in moved[o.name]:
                    continue
                w = o.matrix_world @ v.co
                want = curve(w.y) - (0.02 if o.name == "Cube_003" else 0.0)
                worst = max(worst, abs(w.z - want))
            rep[o.name + "_topdev"] = round(worst, 4)
            if worst > 0.03:
                fail("%s top deviation %.4f" % (o.name, worst))
        else:
            ws = [o.matrix_world @ v.co for v in o.data.vertices]
            blo = (min(w.z for w in ws), max(w.z for w in ws))
            b = before[o.name]
            if abs(blo[0] - b[0]) > 1e-6 or abs(blo[1] - b[1]) > 1e-6:
                fail("untouched object changed: " + o.name)
    rep["untouched_ok"] = True

    keep = {"Cube_003", "Cylinder_022"}
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.name not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.wm.collada_export(filepath=out)
    if not os.path.isfile(out):
        fail("export produced no file: " + out)
    print("STAGEA2_JSON " + json.dumps(rep, sort_keys=True))
    print("STAGEA2_OK " + out + " (blend NOT saved)")


main()
