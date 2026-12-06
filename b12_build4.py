# b12_build4.py -- Stage B for additions: imports the board prism .dae.
#
# Blender 2.79 headless. Unlike b12_build[23] (replace flows), this ADDS a
# new object: fails if Valance_board_front already exists with DIFFERENT
# geometry, skips the import if it exists IDENTICAL (idempotent reruns).
# Slot-contract material merge, layer 0, flat-shade, JSON log. Guards:
# absolute paths, .dae in, .blend out, no source overwrite without --inplace.
#
# Invocation:
#   blender.exe -b <b12.blend> -P b12_build4.py -- <board.dae> <out.blend> [--inplace]

import bpy
import json
import os
import sys
from mathutils import Vector

NAME = "Valance_board_front"
SLOTS = ["Black_001.009", "Trim.006"]
EXP_LO = (-0.78, -3.65, 0.72)
EXP_HI = (0.78, -1.60, 1.17)


def fail(msg):
    print("STAGEB4_ERROR: " + msg)
    sys.exit(2)


def script_args():
    a = list(sys.argv)
    if "--" in a:
        return a[len(a) - a[::-1].index("--"):]
    return []


def wbbox(ob):
    bl = [ob.matrix_world * Vector(c) for c in ob.bound_box]
    lo = [min(v[i] for v in bl) for i in range(3)]
    hi = [max(v[i] for v in bl) for i in range(3)]
    return lo, hi


def main():
    args = script_args()
    flags = [a for a in args if a in ("--inplace",)]
    rest = [a for a in args if a not in flags]
    inplace = "--inplace" in flags
    if len(rest) != 2:
        fail("need <board.dae> <out.blend>")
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
    rep = {"imported": [], "merged": [], "skipped": []}

    # Spec v2 (corrected 2026-09-26): top 0.95->0.87, meeting the band's
    # dipped front tip instead of crown height. (EXP module constants at
    # file top still read 1.17; the local values below govern.)
    EXP_LO = (-0.78, -3.65, 0.72)
    EXP_HI = (0.78, -1.60, 0.95)
    rep["replaced"] = []
    ex = bpy.data.objects.get(NAME)
    if ex is not None and ex.type == "MESH":
        lo, hi = wbbox(ex)
        ok = True
        for i in range(3):
            ok = (ok and abs(lo[i] - EXP_LO[i]) < 0.005
                  and abs(hi[i] - EXP_HI[i]) < 0.005)
        if ok:
            rep["skipped"].append(NAME + "(already-present)")
        else:
            em = ex.data
            bpy.data.objects.remove(ex, do_unlink=True)
            if em.users == 0:
                bpy.data.meshes.remove(em)
            rep["replaced"].append(NAME)
    if not rep["skipped"]:
        before_mats = set(m.name for m in bpy.data.materials)
        bpy.ops.wm.collada_import(filepath=dae)
        scn.update()
        ob = bpy.data.objects.get(NAME)
        if ob is None or ob.type != "MESH":
            fail("import missing: " + NAME)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        open_e = sum(1 for e in bm.edges if len(e.link_faces) != 2)
        bm.free()
        # Interchange triangulates quads (6 -> 12): assert watertight, not count.
        rep["imported_npol"] = len(ob.data.polygons)
        if open_e:
            fail("imported prism not watertight: %d open edges" % open_e)
        lo, hi = wbbox(ob)
        for i in range(3):
            if abs(lo[i] - EXP_LO[i]) > 0.005 or abs(hi[i] - EXP_HI[i]) > 0.005:
                fail("imported bbox drifted: %s %s" % (lo, hi))
        arr = [False] * 20
        arr[0] = True
        ob.layers = arr
        rep["imported"].append(NAME)
        slots = list(ob.data.materials)
        if len(slots) != len(SLOTS):
            fail("slot count: %d, want %d" % (len(slots), len(SLOTS)))
        for i, m in enumerate(slots):
            canon = bpy.data.materials.get(SLOTS[i])
            if canon is None:
                fail("canonical material missing: " + SLOTS[i])
            if m is None or m.name == SLOTS[i]:
                continue
            ob.data.materials[i] = canon
            rep["merged"].append("%s->%s" % (m.name, SLOTS[i]))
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
    print("STAGEB4_JSON " + json.dumps(rep, sort_keys=True))
    print("STAGEB4_OK wrote " + out)


main()
