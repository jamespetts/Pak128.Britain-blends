# s69_fix.py -- deterministic S69 source repair for the see-act loop.
#
# Blender 2.79 headless. Two ops, run in the order given:
#   clean    flat-shade every polygon of every mesh (ai-pipeline error 16)
#            and delete empty mesh objects; prints what it changed.
#   arches   delete any Splasher* objects, then rebuild twelve splasher
#            objects over the three driving axles as CLOSED annular bands
#            (not discs): an inner body band (MainColour1) and an outer
#            lining band (Trim) per wheel side. The shipped predecessor
#            geometry carried full 16-gon end discs that occluded the
#            spoked driving wheels in side view; bands leave the wheel
#            face open below the arch.
#
# Invocation (paths absolute; source overwritten only with --inplace):
#   blender.exe -b <src.blend> -P s69_fix.py -- <out.blend> clean arches [--inplace]
#
# Geometry constants are measured from ger-s69-rebuild.pre-nosplash.blend
# (see ai/temp/probe_backup.txt): wheelset outer face |x|=0.77..0.86,
# splasher shell x band 0.16 wide at |x| 0.77..0.93, driver radius 0.56,
# arch outer radius 0.70, lining outer radius 0.76, axle z-centre from the
# wheelset bbox.
import bmesh
import bpy
import json
import math
import os
import sys
from mathutils import Vector

RIG_NAMES = ("Camera", "Sphere", "Sun", "Lamp")
AXLES = (0.8, -0.45, -1.70)
SIDE_X = ((0.77, 0.93, "R"), (-0.93, -0.77, "L"))
BODY_GAP = 0.14
EDGE_GAP = 0.20
SEGS = 16


def fail(msg):
    print("S69_FIX_ERROR: " + msg)
    sys.exit(2)


def script_args():
    a = list(sys.argv)
    if "--" in a:
        return a[len(a) - a[::-1].index("--"):]
    return []


def wbox(o):
    ws = [o.matrix_world * Vector(v) for v in o.bound_box]
    lo = [min(v[i] for v in ws) for i in range(3)]
    hi = [max(v[i] for v in ws) for i in range(3)]
    return lo, hi


def closed_test(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    open_e = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    bm.free()
    return open_e == 0


def make_band(name, x0, x1, ycen, zcen, r_in, r_out, mat):
    bm = bmesh.new()
    vs = {}
    for s in range(SEGS + 1):
        a = math.pi * s / SEGS
        dy, dz = math.cos(a), math.sin(a)
        for ring, rr in ((0, r_in), (1, r_out)):
            for xi, xx in ((0, x0), (1, x1)):
                vs[(s, ring, xi)] = bm.verts.new(
                    (xx, ycen + rr * dy, zcen + rr * dz))
    for s in range(SEGS):
        bm.faces.new((vs[(s, 1, 0)], vs[(s + 1, 1, 0)],
                      vs[(s + 1, 1, 1)], vs[(s, 1, 1)]))
        bm.faces.new((vs[(s, 0, 1)], vs[(s + 1, 0, 1)],
                      vs[(s + 1, 0, 0)], vs[(s, 0, 0)]))
        bm.faces.new((vs[(s, 0, 0)], vs[(s + 1, 0, 0)],
                      vs[(s + 1, 1, 0)], vs[(s, 1, 0)]))
        bm.faces.new((vs[(s, 1, 1)], vs[(s + 1, 1, 1)],
                      vs[(s + 1, 0, 1)], vs[(s, 0, 1)]))
    bm.faces.new((vs[(0, 0, 0)], vs[(0, 1, 0)], vs[(0, 1, 1)], vs[(0, 0, 1)]))
    bm.faces.new((vs[(SEGS, 0, 1)], vs[(SEGS, 1, 1)],
                  vs[(SEGS, 1, 0)], vs[(SEGS, 0, 0)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    while len(me.materials) < 1:
        me.materials.append(mat)
    for i in range(len(me.materials)):
        me.materials[i] = mat
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.objects.link(ob)
    arr = [False] * 20
    arr[0] = True
    ob.layers = arr
    return ob


def op_clean():
    n = 0
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH" or ob.name in RIG_NAMES:
            continue
        for p in ob.data.polygons:
            if p.use_smooth:
                p.use_smooth = False
                n += 1
    dead = [o.name for o in bpy.context.scene.objects
            if o.type == "MESH" and len(o.data.vertices) == 0]
    for nm in dead:
        bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    print("S69_FIX clean: flattened %d polygons, deleted empty meshes %s"
          % (n, dead or "none"))


def op_arches():
    body = bpy.data.materials.get("MainColour1")
    edge = None
    for m in bpy.data.materials:
        if m is not None and m.name.startswith("Trim"):
            edge = m
            break
    if body is None or edge is None:
        fail("MainColour1 or Trim material missing")
    gone = [o.name for o in bpy.context.scene.objects
            if o.type == "MESH" and o.name.startswith("Splasher")]
    for nm in gone:
        bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    made = []
    for ai, ax in enumerate(AXLES):
        cands = []
        for o in bpy.context.scene.objects:
            if o.type != "MESH" or len(o.data.polygons) < 800:
                continue
            lo, hi = wbox(o)
            if abs((lo[1] + hi[1]) * 0.5 - ax) < 0.15 and hi[2] < 1.6:
                cands.append(o)
        if len(cands) != 1:
            fail("axle %d (%.2f): %d wheelsets, need exactly 1"
                 % (ai, ax, len(cands)))
        lo, hi = wbox(cands[0])
        r = max(hi[1] - lo[1], hi[2] - lo[2]) * 0.5
        ycen = (lo[1] + hi[1]) * 0.5
        zcen = (lo[2] + hi[2]) * 0.5
        for x0, x1, side in SIDE_X:
            for tag, rin, rout, mat in (
                    ("arch", r * 0.80, r + BODY_GAP, body),
                    ("edge", r + BODY_GAP, r + EDGE_GAP, edge)):
                ob = make_band("Splasher_%s_ax%d_%s" % (tag, ai, side),
                               x0, x1, ycen, zcen, rin, rout, mat)
                made.append({"name": ob.name, "verts": len(ob.data.vertices),
                             "faces": len(ob.data.polygons),
                             "closed": closed_test(ob),
                             "bbox": [round(v, 3) for v in wbox(ob)[0]] +
                                     [round(v, 3) for v in wbox(ob)[1]]})
    print("S69_FIX arches: removed %s" % (gone or "none"))
    print("ARCH_JSON " + json.dumps(made, sort_keys=True))


def main():
    args = script_args()
    flags = [a for a in args if a in ("--inplace",)]
    rest = [a for a in args if a not in flags]
    inplace = "--inplace" in flags
    if len(rest) < 2:
        fail("need <out.blend> <op> [op...]")
    out, ops = rest[0], rest[1:]
    src = bpy.data.filepath
    if not os.path.isabs(out):
        fail("output path must be absolute: " + out)
    if not out.lower().endswith(".blend"):
        fail("refusing non-.blend output: " + out)
    if (not inplace and
            os.path.normcase(os.path.abspath(out)) ==
            os.path.normcase(os.path.abspath(src))):
        fail("refusing to overwrite the source blend (pass --inplace): " + out)
    scn = bpy.context.scene
    scn.layers = [True] * len(scn.layers)
    scn.update()
    for op in ops:
        if op == "clean":
            op_clean()
        elif op == "arches":
            op_arches()
        else:
            fail("unknown op: " + op)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    if not os.path.isfile(out):
        fail("save produced no file: " + out)
    print("S69_FIX_OK wrote " + out)


main()
