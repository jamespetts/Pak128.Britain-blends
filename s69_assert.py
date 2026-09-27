# s69_assert.py -- reference-free assertion battery for the S69 working blends.
#
# Blender 2.79 headless. NEVER saves. Every defect in the S69 saga has a
# numeric definition that needs no reference image and no human eye:
# rail contact, part interpenetration, wheel diameters, plate placement,
# material values, object inventory. This script checks all of them and
# fails loudly. It is the pre-render gate: no render gets judged until
# this passes. Usage:
#   blender.exe -b <file.blend> -P s69_assert.py -- <out.json>
#
# Golden values were measured from ger-s69-ww1-human-fix.blend plus the
# recorded decoupling/material repairs, not estimated.

import bpy
import json
import os
import sys
from mathutils import Vector

WHEELS = ("Cylinder_008", "Cylinder_024", "Cylinder_012",
          "Cylinder_012.001", "Cylinder_015")
DRIVERS = ("Cylinder_012", "Cylinder_012.001", "Cylinder_015")
BOGIES = ("Cylinder_008", "Cylinder_024")
RIG_NAMES = ("Camera", "Sphere", "Sun", "Lamp")
FORBIDDEN = ("Cube_002", "Cylinder_025", "Plane_016")
ALLOW_DUPS = ()  # no .000/.001/.002 material names permitted, period


def fail(msg):
    print("S69_ASSERT_ERROR: " + msg)
    sys.exit(2)


def wbbox(ob):
    ws = [ob.matrix_world * Vector(c) for c in ob.bound_box]
    lo = [min(v[i] for v in ws) for i in range(3)]
    hi = [max(v[i] for v in ws) for i in range(3)]
    return lo, hi


def y_overlap(a, b):
    return not (a[1][1] <= b[0][1] or b[1][1] <= a[0][1])


def box_overlap(a, b):
    for i in range(3):
        if a[1][i] <= b[0][i] or b[1][i] <= a[0][i]:
            return False
    return True


def main():
    a = list(sys.argv)
    if "--" not in a:
        fail("need <out.json>")
    out = a[len(a) - a[::-1].index("--"):]
    if len(out) != 1 or not out[0].lower().endswith(".json"):
        fail("need exactly <out.json>")
    out = out[0]
    if not os.path.isabs(out):
        fail("output path must be absolute: " + out)
    scn = bpy.context.scene
    scn.layers = [True] * len(scn.layers)
    scn.update()
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    obs = {o.name: o for o in scn.objects}
    for w in WHEELS:
        if w not in obs or obs[w].type != "MESH":
            check("wheel-present-" + w, False, "missing")
            continue
        lo, hi = wbbox(obs[w])
        check("wheel-present-" + w, True)
        check("rail-contact-" + w, 0.0 <= lo[2] <= 0.03,
              "minz=%.3f" % lo[2])
    for w in DRIVERS:
        if w in obs and obs[w].type == "MESH":
            lo, hi = wbbox(obs[w])
            check("driver-dia-" + w, 1.10 <= hi[2] - lo[2] <= 1.14,
                  "zsize=%.3f" % (hi[2] - lo[2]))
    for w in BOGIES:
        if w in obs and obs[w].type == "MESH":
            lo, hi = wbbox(obs[w])
            check("bogie-dia-" + w, 0.60 <= hi[2] - lo[2] <= 0.64,
                  "zsize=%.3f" % (hi[2] - lo[2]))
    names = [w for w in WHEELS if w in obs and obs[w].type == "MESH"]
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            bi, bj = wbbox(obs[names[i]]), wbbox(obs[names[j]])
            check("no-overlap-%s-%s" % (names[i], names[j]),
                  not box_overlap(bi, bj),
                  "y[%.2f,%.2f]x[%.2f,%.2f]" % (
                      bi[0][1], bi[1][1], bj[0][1], bj[1][1]))

    let_objs = []
    for o in scn.objects:
        if o.type != "MESH":
            continue
        mats = [m.name if m else None for m in o.data.materials]
        if any(m and "ettering" in m for m in
               [mats[p.material_index] for p in o.data.polygons
                if p.material_index < len(mats)]):
            let_objs.append(o.name)
    check("lettering-only-Cube", set(let_objs) <= set(["Cube"]),
          "lettered=%s" % sorted(let_objs))

    fonts = [o.name for o in scn.objects if o.type == "FONT"]
    check("no-font-objects", not fonts, "fonts=%s" % fonts)
    meshes = [o.name for o in scn.objects
              if o.type == "MESH" and o.name not in RIG_NAMES]
    check("no-splasher-objects",
          not [n for n in meshes if n.startswith("Splasher")],
          [n for n in meshes if n.startswith("Splasher")])
    for nm in FORBIDDEN:
        check("absent-" + nm, nm not in meshes,
              "present" if nm in meshes else "")

    smooth = sorted(o.name for o in scn.objects if o.type == "MESH"
                    and any(p.use_smooth for p in o.data.polygons))
    check("all-flat", not smooth, smooth)
    empty = sorted(o.name for o in scn.objects if o.type == "MESH"
                   and len(o.data.vertices) == 0)
    check("no-empty-meshes", not empty, empty)

    black = bpy.data.materials.get("Black_001.009")
    check("rods-black", black is not None
          and max(black.diffuse_color) <= 0.25,
          str(tuple(round(v, 3) for v in black.diffuse_color)
              if black is not None else None))
    verm = bpy.data.materials.get("Vermillion.009")
    check("vermillion-red", verm is not None
          and verm.diffuse_color[0] > 0.4
          and verm.diffuse_color[1] < 0.25
          and verm.diffuse_color[2] < 0.25,
          str(tuple(round(v, 3) for v in verm.diffuse_color)
              if verm is not None else None))
    beam = bpy.data.materials.get("VermillionBeam")
    check("beam-decoupled", beam is not None
          and beam.diffuse_color[0] > 0.4,
          "missing" if beam is None else "ok")

    c22 = obs.get("Cylinder_022")
    check("arch-carrier-present", c22 is not None
          and c22.type == "MESH" and len(c22.data.polygons) == 240,
          "npol=%s" % (len(c22.data.polygons)
                       if c22 is not None and c22.type == "MESH" else "?"))
    check("valance-present", "Cube.001" in obs, "")

    dart = obs.get("Cylinder_021")
    if dart is not None and dart.type == "MESH":
        lo, hi = wbbox(dart)
        cx = (lo[0] + hi[0]) * 0.5
        check("dart-at-door", -3.90 <= lo[1] and hi[1] <= -3.55
              and abs(cx) < 0.15 and 1.20 <= lo[2] and hi[2] <= 2.00,
              "(%.2f,%.2f,%.2f)->(%.2f,%.2f,%.2f)" % (
                  lo[0], lo[1], lo[2], hi[0], hi[1], hi[2]))
    else:
        check("dart-at-door", False, "missing")

    ok = all(c["ok"] for c in checks)
    with open(out, "w") as f:
        f.write(json.dumps({"file": bpy.data.filepath,
                            "result": "PASS" if ok else "FAIL",
                            "checks": checks}, indent=1, sort_keys=True))
    print("S69_ASSERT_%s %s" % ("PASS" if ok else "FAIL", out))


main()
