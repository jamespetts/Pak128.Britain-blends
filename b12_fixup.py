# b12_fixup.py -- B12/3 non-geometry corrections (2.79 headless).
#
# No mesh shape changes here (those go through 2.81 Stage A): object
# deletion, material-slot reassignment, and display flags only.
#   1. Delete Cube.001 (S69 splasher-replica valance; B12/3 has no splashers;
#      straight-plate coverage remains via Cylinder_022 + Cube_003).
#   2. Cube_009 all faces -> Black_001.009 (a full-width green plate at rod
#      height reads as green coupling rods; prototype shows dark works).
#   3. Plane_008/Plane_010 show_double_sided=True (both planes face +X only;
#      left cab windows were backface-culled).
# Flat assert + JSON log. Refuses source overwrite without --inplace.
#
# Invocation:
#   blender.exe -b <b12.blend> -P b12_fixup.py -- <out.blend> [--inplace]

import bpy
import json
import os
import sys
from mathutils import Vector


def wbbox(ob):
    bl = [ob.matrix_world * Vector(c) for c in ob.bound_box]
    lo = [min(v[i] for v in bl) for i in range(3)]
    hi = [max(v[i] for v in bl) for i in range(3)]
    return lo, hi


def flip_winding(ob):
    # Reverse face winding in place-geometry terms: vertex coordinates are
    # bit-identical afterwards (bbox must verify identical); only normals flip.
    me = ob.data
    before = wbbox(ob)
    verts = [v.co.copy() for v in me.vertices]
    faces = [list(p.vertices) for p in me.polygons]
    smooth = [p.use_smooth for p in me.polygons]
    midx = [p.material_index for p in me.polygons]
    mats = [m for m in me.materials]
    new = bpy.data.meshes.new(me.name)
    new.from_pydata(verts, [], [list(reversed(f)) for f in faces])
    new.update()
    for m in mats:
        new.materials.append(m)
    for p, s, mi in zip(new.polygons, smooth, midx):
        p.use_smooth = s
        p.material_index = mi
    ob.data = new
    scn = bpy.context.scene
    scn.update()
    after = wbbox(ob)
    for i in range(3):
        if abs(before[0][i] - after[0][i]) > 1e-6 or \
           abs(before[1][i] - after[1][i]) > 1e-6:
            raise RuntimeError("flip moved geometry on " + ob.name)
    if me.users == 0:
        bpy.data.meshes.remove(me)


def fail(msg):
    print("B12_FIXUP_ERROR: " + msg)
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
    if len(rest) != 1 or not rest[0].lower().endswith(".blend"):
        fail("need <out.blend>")
    out = rest[0]
    if not os.path.isabs(out):
        fail("output must be absolute: " + out)
    src = bpy.data.filepath
    if (not inplace and os.path.normcase(os.path.abspath(out)) ==
            os.path.normcase(os.path.abspath(src))):
        fail("refusing to overwrite the source (pass --inplace): " + out)
    scn = bpy.context.scene
    scn.layers = [True] * len(scn.layers)
    scn.update()
    rep = {"deleted": []}

    ob = bpy.data.objects.get("Cube.001")
    if ob is None:
        rep["deleted"].append("Cube.001(already-gone)")
    else:
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
        rep["deleted"].append("Cube.001")
    scn.update()

    black = bpy.data.materials.get("Black_001.009")
    if black is None or max(black.diffuse_color) > 0.25:
        fail("Black_001.009 missing or not black")
    val = bpy.data.objects.get("Cube_009")
    if val is None:
        fail("Cube_009 missing")
    if black.name not in [m.name if m else None for m in val.data.materials]:
        val.data.materials.append(black)
    vi = [m.name if m else None for m in val.data.materials].index(black.name)
    for p in val.data.polygons:
        p.material_index = vi
    rep["valance_mat"] = black.name

    # B12/3 underworks read: MainColour faces on the frames (Cube_003) and
    # the redundant band (Cylinder_013) go black (tier-1: black frames and
    # valance below the plate; green boiler above). Vermillion lining kept.
    if black.name not in [m.name if m else None for m in []]:
        pass
    for nm in ("Cube_003", "Cylinder_013"):
        o = bpy.data.objects.get(nm)
        if o is None or o.type != "MESH":
            fail("missing: " + nm)
        if black.name not in [m.name if m else None for m in o.data.materials]:
            o.data.materials.append(black)
        bi = [m.name if m else None for m in o.data.materials].index(black.name)
        n = 0
        for p in o.data.polygons:
            mats = [m.name if m else None for m in o.data.materials]
            cur = mats[p.material_index] if p.material_index < len(mats) else None
            if cur is not None and cur.startswith("MainColour"):
                p.material_index = bi
                n += 1
        rep[nm + "_blackened"] = n

    # Windows: normals outward, centers outboard of the cab walls
    # (they sat coplanar/buried and read as absent), double-sided kept.
    for nm, want_x, want_nx in (("Plane_008", 0.90, 1.0),
                                ("Plane_010", -0.87, -1.0)):
        o = bpy.data.objects.get(nm)
        if o is None or o.type != "MESH":
            fail("window missing: " + nm)
        me = o.data
        nx = sum((o.matrix_world.to_3x3() * p.normal).normalized().x
                 for p in me.polygons) / max(len(me.polygons), 1)
        flipped = False
        if nx * want_nx < 0:
            try:
                flip_winding(o)
            except Exception as e:
                fail("flip failed on %s: %s" % (nm, e))
            flipped = True
        me = o.data
        lo, hi = wbbox(o)
        dx = want_x - (lo[0] + hi[0]) * 0.5
        m = o.matrix_world.copy()
        m.translation = m.translation + Vector((dx, 0.0, 0.0))
        o.matrix_world = m
        try:
            me.show_double_sided = True
        except Exception as e:
            fail("double-sided flag failed on %s: %s" % (nm, e))
        scn.update()
        lo2, hi2 = wbbox(o)
        nx2 = sum((o.matrix_world.to_3x3() * p.normal).normalized().x
                  for p in me.polygons) / max(len(me.polygons), 1)
        rep[nm] = {"flipped": flipped,
                   "cx": round((lo2[0] + hi2[0]) * 0.5, 4),
                   "nx": round(nx2, 3)}
        if abs((lo2[0] + hi2[0]) * 0.5 - want_x) > 1e-4 or nx2 * want_nx <= 0:
            fail("window post-condition failed on " + nm)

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
    print("B12_FIXUP_JSON " + json.dumps(rep, sort_keys=True))
    print("B12_FIXUP_OK wrote " + out)


main()
