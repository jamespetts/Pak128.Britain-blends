# b12_board.py -- build the front valance board prism (2.81).
#
# Blender 2.81 headless. The B12/3 running plate must continue forward from
# the valance band toward the smokebox (tier-1: higher over drivers, lower
# at front); nothing covers Y -3.65..-1.60 above the bogie. Builds ONE
# closed box-section prism (deterministic bmesh construction, never a
# reshape of existing meshes), verifies closed-manifold + bbox + bogie
# clearance, exports ONLY it to scratch .dae, QUITS WITHOUT SAVING.
#
# Spec (photo-estimated, stated tolerances): x -0.78..0.78 (tucked inside
# the band's +-0.86: no coplanar sides); y -3.65..-1.60 (0.11 overlap into
# the band, 0.04 clear of the smokebox rear); bottom z 0.72 flat;
# top z 0.95 -> 0.87 sloping forward, meeting the band's dipped front tip
# (~0.915) instead of crown height; top face Trim, rest Black.
#
# Invocation:
#   blender281.exe -b <b12.blend> -P b12_board.py -- <out.dae>

import bmesh
import bpy
import json
import os
import sys
from mathutils import Vector

X0, X1 = -0.78, 0.78
Y0, Y1 = -3.65, -1.60
ZBOT = 0.72
ZT1, ZT0 = 0.95, 0.87
# (v2: rear meets the band's dipped front tip ~0.915, NOT crown height)


def fail(msg):
    print("BOARD_ERROR: " + msg)
    sys.exit(2)


def ztop(y):
    return ZT0 + (y - Y0) * (ZT1 - ZT0) / (Y1 - Y0)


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
    rep = {}

    bog = bpy.data.objects.get("Cylinder_008")
    if bog is None or bog.type != "MESH":
        fail("bogie wheelset missing")
    ws = [bog.matrix_world @ v.co for v in bog.data.vertices]
    btop = max(w.z for w in ws)
    rep["bogie_top"] = round(btop, 3)
    if ZBOT - btop < 0.03:
        fail("board bottom collides with bogie: gap %.3f" % (ZBOT - btop))
    rep["clearance"] = round(ZBOT - btop, 3)

    bm = bmesh.new()
    v = [bm.verts.new((X0, Y0, ZBOT)), bm.verts.new((X1, Y0, ZBOT)),
         bm.verts.new((X1, Y1, ZBOT)), bm.verts.new((X0, Y1, ZBOT)),
         bm.verts.new((X0, Y0, ztop(Y0))), bm.verts.new((X1, Y0, ztop(Y0))),
         bm.verts.new((X1, Y1, ztop(Y1))), bm.verts.new((X0, Y1, ztop(Y1)))]
    bm.verts.ensure_lookup_table()
    faces = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6),
             (1, 2, 6, 5), (3, 0, 4, 7)]
    bf = []
    for f in faces:
        bf.append(bm.faces.new([v[i] for i in f]))
    bmesh.ops.recalc_face_normals(bm, faces=bf)
    me = bpy.data.meshes.new("Valance_board_front")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    for mn in ("Black_001.009", "Trim.006"):
        m = bpy.data.materials.get(mn)
        if m is None:
            m = bpy.data.materials.new(mn)
        me.materials.append(m)
    bi = [m.name for m in me.materials].index("Black_001.009")
    ti = [m.name for m in me.materials].index("Trim.006")
    # top face = the one whose verts are all above ZBOT+0.1
    for p in me.polygons:
        if all(me.vertices[i].co.z > ZBOT + 0.1 for i in p.vertices):
            p.material_index = ti
        else:
            p.material_index = bi
    ob = bpy.data.objects.new("Valance_board_front", me)
    bpy.context.scene.collection.objects.link(ob)

    # closed-manifold proof on the built mesh
    bm2 = bmesh.new()
    bm2.from_mesh(me)
    open_e = sum(1 for e in bm2.edges if len(e.link_faces) != 2)
    bm2.free()
    if open_e:
        fail("prism not closed: %d open edges" % open_e)
    rep["closed"] = True
    ws = [Vector(c) for c in ob.bound_box]
    lo = [min(v[i] for v in ws) for i in range(3)]
    hi = [max(v[i] for v in ws) for i in range(3)]
    exp_lo = [X0, Y0, ZBOT]
    exp_hi = [X1, Y1, ZT1]
    for i in range(3):
        if abs(lo[i] - exp_lo[i]) > 0.002 or abs(hi[i] - exp_hi[i]) > 0.002:
            fail("bbox mismatch: %s vs %s" % (lo + hi, exp_lo + exp_hi))
    rep["bbox_ok"] = True

    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.name != "Valance_board_front":
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.wm.collada_export(filepath=out)
    if not os.path.isfile(out):
        fail("export produced no file: " + out)
    print("BOARD_JSON " + json.dumps(rep, sort_keys=True))
    print("BOARD_OK " + out + " (blend NOT saved)")


main()
