# b12_stageA.py -- B12/3 geometry deltas in modern Blender (2.81).
#
# Blender 2.81 headless. Loads a fixed S69 working blend, reshapes the 8
# boiler/cab/valance objects by world-space vertex ops, verifies numeric
# post-conditions, exports ONLY those objects to scratch .dae, and QUITS
# WITHOUT SAVING (2.81 must never write a repo .blend: 2.79 cannot open it).
#
# Invocation:
#   blender281.exe -b <src.blend> -P b12_stageA.py -- <out.dae>
#
# Constants (Stage-2 spec): boiler factor F=1.0798 about axis (0.02, 1.821);
# round-top radius 0.474; cab rear 2.08->1.88; valance crowns to z=1.17.
# All guards absolute-path, .dae-only output.

import bpy
import json
import os
import sys
from mathutils import Vector

AX, AZ, F = 0.02, 1.821, 1.0798
ROUND_R = 0.474
CAB_CUT, CAB_DY = 1.85, 0.20
PLATE_Z = 1.17
BOX_ZMIN, BOX_R = 1.3, 0.45
ROUND_ZMIN, ROUND_XMIN = 2.02, 0.20
SCALE_OBJS = ("Cylinder_011.001", "Cylinder_020", "Cylinder_014")


def fail(msg):
    print("STAGEA_ERROR: " + msg)
    sys.exit(2)


def args_after():
    a = list(sys.argv)
    if "--" not in a:
        fail("need <out.dae>")
    r = a[len(a) - a[::-1].index("--"):]
    if len(r) != 1 or not r[0].lower().endswith(".dae"):
        fail("need exactly <out.dae>")
    if not os.path.isabs(r[0]):
        fail("output must be absolute: " + r[0])
    return r[0]


def wbox(ob):
    ws = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = [min(v[i] for v in ws) for i in range(3)]
    hi = [max(v[i] for v in ws) for i in range(3)]
    return lo, hi


def world_verts(ob):
    return [ob.matrix_world @ v.co for v in ob.data.vertices]


def write_world(ob, new_ws):
    inv = ob.matrix_world.inverted()
    for v, w in zip(ob.data.vertices, new_ws):
        v.co = inv @ w
    bpy.context.view_layer.update()


def scale_xz(ws):
    return [Vector((AX + (w.x - AX) * F, w.y, AZ + (w.z - AZ) * F))
            for w in ws]


def main():
    out = args_after()
    scn = bpy.context.scene
    obs = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    for n in list(SCALE_OBJS) + ["Cube_005", "Cylinder_010", "Cube_007",
                                 "Cube_006", "Cylinder_022"]:
        if n not in obs:
            fail("object missing: " + n)
    rep = {}

    before = {n: wbox(obs[n]) for n in obs}
    o = obs["Cube_005"]
    ws = world_verts(o)
    out_ws = []
    for w in ws:
        if w.z > BOX_ZMIN:
            w = Vector((AX + (w.x - AX) * F, w.y, AZ + (w.z - AZ) * F))
            dx, dz = w.x - AX, w.z - AZ
            r = (dx * dx + dz * dz) ** 0.5
            if r > BOX_R:
                w = Vector((AX + dx / r * BOX_R, w.y, AZ + dz / r * BOX_R))
        out_ws.append(w)
    write_world(o, out_ws)

    o = obs["Cylinder_010"]
    ws = scale_xz(world_verts(o))
    out_ws = []
    for w in ws:
        if w.z > ROUND_ZMIN and abs(w.x - AX) > ROUND_XMIN:
            dx, dz = w.x - AX, w.z - AZ
            r = (dx * dx + dz * dz) ** 0.5 or 1e-9
            w = Vector((AX + dx / r * ROUND_R, w.y, AZ + dz / r * ROUND_R))
        out_ws.append(w)
    write_world(o, out_ws)

    for n in SCALE_OBJS + ("Cube_007",):
        write_world(obs[n], scale_xz(world_verts(obs[n])))

    o = obs["Cube_006"]
    write_world(o, [Vector((w.x, w.y - CAB_DY if w.y > CAB_CUT else w.y, w.z))
                    for w in world_verts(o)])

    o = obs["Cylinder_022"]
    write_world(o, [Vector((w.x, w.y, PLATE_Z if w.z > PLATE_Z else w.z))
                    for w in world_verts(o)])

    scn.update() if hasattr(scn, "update") else None
    bpy.context.view_layer.update()
    after = {n: wbox(obs[n]) for n in obs}

    def ratio(n, axis, edge):
        b, a = before[n], after[n]
        return ((a[edge][axis] - (AX if axis in (0,) else AZ)) /
                (b[edge][axis] - (AX if axis in (0,) else AZ)))

    for n in SCALE_OBJS + ("Cube_007",):
        for axis, edge in ((0, 1), (2, 1)):
            r = ratio(n, axis, edge)
            if abs(r - F) > 0.005:
                fail("%s scale ratio %.4f, want %.4f" % (n, r, F))
    rep["scale_ratio_ok"] = sorted(SCALE_OBJS) + ["Cube_007"]

    cb = after["Cube_006"]
    if abs(cb[1][1] - 1.88) > 0.01:
        fail("cab rear %.3f, want 1.88" % cb[1][1])
    rep["cab_rear"] = round(cb[1][1], 3)

    vb = after["Cylinder_022"]
    if abs(vb[1][2] - PLATE_Z) > 0.005:
        fail("valance top %.3f, want %.3f" % (vb[1][2], PLATE_Z))
    rep["valance_top"] = round(vb[1][2], 3)

    worst = 0.0
    for w in world_verts(obs["Cylinder_010"]):
        if w.z > ROUND_ZMIN:
            dx, dz = w.x - AX, w.z - AZ
            worst = max(worst, abs((dx * dx + dz * dz) ** 0.5 - ROUND_R))
    if worst > 0.015:
        fail("round-top deviation %.4f" % worst)
    rep["round_dev"] = round(worst, 4)

    worst = 0.0
    for w in world_verts(obs["Cube_005"]):
        if w.z > BOX_ZMIN:
            dx, dz = w.x - AX, w.z - AZ
            worst = max(worst, (dx * dx + dz * dz) ** 0.5)
    if worst > BOX_R + 0.001:
        fail("firebox clamp %.4f" % worst)
    rep["box_rmax"] = round(worst, 4)

    keep = set(list(SCALE_OBJS) + ["Cube_005", "Cylinder_010", "Cube_007",
                                   "Cube_006", "Cylinder_022"])
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.name not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.wm.collada_export(filepath=out)
    if not os.path.isfile(out):
        fail("export produced no file: " + out)
    print("STAGEA_JSON " + json.dumps(rep, sort_keys=True))
    print("STAGEA_OK " + out + " (blend NOT saved)")


main()
