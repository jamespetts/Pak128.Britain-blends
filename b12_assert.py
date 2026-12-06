# b12_assert.py -- B12/3 verification: operation checks + S69 carry-overs.
#
# Blender 2.79 headless. NEVER saves. Checks the Stage-A transforms by RATIO
# against the matching S69 working blend (proves the operation was applied;
# never blesses absolute dimensions), plus the S69 battery items that still
# apply (rail contact, overlap, diameters, fonts, inventory, flatness,
# materials, dart). Usage:
#   blender.exe -b <b12.blend> -P b12_assert.py -- <s69ref.blend> <out.json>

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
AXIS_X, AXIS_Z, F = 0.02, 1.821, 1.0798
ROUND_R = 0.474
SCALE_OBJS = ("Cylinder_011.001", "Cylinder_020", "Cylinder_014", "Cube_007")


def fail(msg):
    print("B12_ASSERT_ERROR: " + msg)
    sys.exit(2)


def wbbox(ob):
    ws = [ob.matrix_world * Vector(c) for c in ob.bound_box]
    lo = [min(v[i] for v in ws) for i in range(3)]
    hi = [max(v[i] for v in ws) for i in range(3)]
    return lo, hi


def box_overlap(a, b):
    for i in range(3):
        if a[1][i] <= b[0][i] or b[1][i] <= a[0][i]:
            return False
    return True


def snap(scn):
    boxes, npols = {}, {}
    for o in scn.objects:
        if o.type != "MESH" or o.name in RIG_NAMES:
            continue
        boxes[o.name] = wbbox(o)
        npols[o.name] = len(o.data.polygons)
    return boxes, npols


def main():
    a = list(sys.argv)
    if "--" not in a:
        fail("need <s69ref.blend> <out.json>")
    r = a[len(a) - a[::-1].index("--"):]
    if len(r) != 2 or not r[1].lower().endswith(".json"):
        fail("need <s69ref.blend> <out.json>")
    ref_path, out = r
    if not os.path.isabs(ref_path) or not os.path.isabs(out):
        fail("paths must be absolute")
    if not os.path.isfile(ref_path):
        fail("ref not found: " + ref_path)
    tgt_path = bpy.data.filepath
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    bpy.ops.wm.open_mainfile(filepath=ref_path)
    scn = bpy.context.scene
    scn.layers = [True] * len(scn.layers)
    scn.update()
    ref_boxes, ref_npols = snap(scn)

    bpy.ops.wm.open_mainfile(filepath=tgt_path)
    scn = bpy.context.scene
    scn.layers = [True] * len(scn.layers)
    scn.update()
    obs = {o.name: o for o in scn.objects}
    new_boxes, new_npols = snap(scn)

    for nm in SCALE_OBJS:
        if nm not in new_boxes or nm not in ref_boxes:
            check("ratio-" + nm, False, "missing")
            continue
        (rlo, rhi), (nlo, nhi) = ref_boxes[nm], new_boxes[nm]
        rx = (rhi[0] - AXIS_X) or 1e-9
        rz = (rhi[2] - AXIS_Z) or 1e-9
        qx = (nhi[0] - AXIS_X) / rx
        qz = (nhi[2] - AXIS_Z) / rz
        check("ratio-" + nm, abs(qx - F) < 0.005 and abs(qz - F) < 0.005,
              "qx=%.4f qz=%.4f" % (qx, qz))
    for nm in SCALE_OBJS:
        if nm in new_npols and nm in ref_npols:
            check("npol-preserved-" + nm,
                  new_npols[nm] == ref_npols[nm],
                  "%d vs %d" % (new_npols[nm], ref_npols[nm]))

    if "Cube_006" in new_boxes:
        check("cab-rear", abs(new_boxes["Cube_006"][1][1] - 1.88) < 0.01,
              "maxy=%.3f" % new_boxes["Cube_006"][1][1])
    else:
        check("cab-rear", False, "missing")
    ST = ((2.07, 1.20), (1.87, 1.20), (1.33, 1.24), (0.09, 1.25),
          (-1.16, 1.24), (-1.71, 1.18), (-2.5, 1.10), (-3.5, 1.02),
          (-4.31, 0.98), (-4.51, 0.98))

    def curve(y):
        if y >= ST[0][0]:
            return ST[0][1]
        for (y1, z1), (y0, z0) in zip(ST, ST[1:]):
            if y0 <= y <= y1:
                f = (y - y0) / (y1 - y0) if y1 != y0 else 0.0
                return z0 + f * (z1 - z0)
        return ST[-1][1]

    def top_at(ob, y0, y1):
        best = None
        for v in ob.data.vertices:
            w = ob.matrix_world * v.co
            if y0 <= w.y <= y1:
                if best is None or w.z > best:
                    best = w.z
        return best

    o = obs.get("Cylinder_022")
    if o is not None and o.type == "MESH":
        for sy in (-1.16, 0.09, 1.33):
            t = top_at(o, sy - 0.15, sy + 0.15)
            check("plate-curve-022-%.2f" % sy,
                  t is not None and abs(t - curve(sy)) < 0.04,
                  "top=%.3f want=%.3f" % (t if t is not None else -1,
                                          curve(sy)))
    else:
        check("plate-curve-022", False, "missing")
    # Frames are restored S69 state: must equal the S69 working blend
    # exactly. The valance band (022) stands above them as a lip.
    o = obs.get("Cube_003")
    if (o is not None and o.type == "MESH"
            and "Cube_003" in new_boxes and "Cube_003" in ref_boxes):
        (rlo, rhi), (nlo, nhi) = ref_boxes["Cube_003"], new_boxes["Cube_003"]
        ok = all(abs(nlo[i] - rlo[i]) < 0.005
                 and abs(nhi[i] - rhi[i]) < 0.005 for i in range(3))
        check("frames-match-s69", ok,
              "new=(%.2f,%.2f,%.2f)->(%.2f,%.2f,%.2f)" % (
                  nlo[0], nlo[1], nlo[2], nhi[0], nhi[1], nhi[2]))
        o2 = obs.get("Cylinder_022")
        bd = obs.get("Valance_board_front")
        if (o2 is not None and o2.type == "MESH" and bd is not None
                and bd.type == "MESH"):
            tV = top_at(o2, -1.85, -1.55)
            tB = top_at(bd, -1.75, -1.60)
            check("plate-continuous", tV is not None and tB is not None
                  and abs(tV - tB) < 0.06,
                  "band=%.3f board=%.3f" % (
                      tV if tV is not None else -1,
                      tB if tB is not None else -1))
            tF = top_at(o, -2.0, -1.71)
            check("frames-tucked", tF is not None and tF < 1.05,
                  "frametop=%.3f" % (tF if tF is not None else -1))
    else:
        check("frames-match-s69", False, "missing")

    o = obs.get("Cylinder_010")
    if o is not None and o.type == "MESH":
        worst = 0.0
        for v in o.data.vertices:
            w = o.matrix_world * v.co
            if w.z > 2.02:
                dx, dz = w.x - AXIS_X, w.z - AXIS_Z
                worst = max(worst, abs((dx * dx + dz * dz) ** 0.5 - ROUND_R))
        check("round-top", worst < 0.015, "dev=%.4f" % worst)
    else:
        check("round-top", False, "missing")
    o = obs.get("Cube_005")
    if o is not None and o.type == "MESH":
        worst = 0.0
        for v in o.data.vertices:
            w = o.matrix_world * v.co
            if w.z > 1.3:
                dx, dz = w.x - AXIS_X, w.z - AXIS_Z
                worst = max(worst, (dx * dx + dz * dz) ** 0.5)
        check("box-clamp", worst <= 0.451, "rmax=%.4f" % worst)
    else:
        check("box-clamp", False, "missing")

    for w in WHEELS:
        if w not in obs or obs[w].type != "MESH":
            check("wheel-present-" + w, False, "missing")
            continue
        lo, hi = wbbox(obs[w])
        check("rail-contact-" + w, 0.0 <= lo[2] <= 0.03,
              "minz=%.3f" % lo[2])
    names = [w for w in WHEELS if w in obs and obs[w].type == "MESH"]
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            bi, bj = wbbox(obs[names[i]]), wbbox(obs[names[j]])
            check("no-overlap-%s-%s" % (names[i], names[j]),
                  not box_overlap(bi, bj), "")
    fonts = [o.name for o in scn.objects if o.type == "FONT"]
    check("no-font-objects", not fonts, "fonts=%s" % fonts)
    meshes = [o.name for o in scn.objects
              if o.type == "MESH" and o.name not in RIG_NAMES]
    check("no-splasher-objects",
          not [n for n in meshes if n.startswith("Splasher")], "")
    for nm in ("Cube_002", "Cylinder_025", "Plane_016"):
        check("absent-" + nm, nm not in meshes, "")
    smooth = sorted(o.name for o in scn.objects if o.type == "MESH"
                    and any(p.use_smooth for p in o.data.polygons))
    check("all-flat", not smooth, smooth)
    empty = sorted(o.name for o in scn.objects if o.type == "MESH"
                   and len(o.data.vertices) == 0)
    check("no-empty-meshes", not empty, empty)
    black = bpy.data.materials.get("Black_001.009")
    check("rods-black", black is not None
          and max(black.diffuse_color) <= 0.25, "")
    verm = bpy.data.materials.get("Vermillion.009")
    check("vermillion-red", verm is not None
          and verm.diffuse_color[0] > 0.4
          and verm.diffuse_color[1] < 0.25
          and verm.diffuse_color[2] < 0.25, "")
    beam = bpy.data.materials.get("VermillionBeam")
    check("beam-decoupled", beam is not None
          and beam.diffuse_color[0] > 0.4, "")
    for nm in ("Cube_003", "Cylinder_013", "Cube_009"):
        o = obs.get(nm)
        if o is not None and o.type == "MESH":
            mats = [m.name if m else None for m in o.data.materials]
            green = [p.index for p in o.data.polygons
                     if (mats[p.material_index]
                         if p.material_index < len(mats) else None)
                     is not None and (mats[p.material_index]
                     if p.material_index < len(mats) else "").startswith(
                         "MainColour")]
            check("no-green-" + nm, not green,
                  "greenfaces=%d" % len(green))
        else:
            check("no-green-" + nm, False, "missing")
    bd = obs.get("Valance_board_front")
    if bd is not None and bd.type == "MESH":
        lo, hi = wbbox(bd)
        check("board-bbox", abs(lo[0] + 0.78) < 0.005
              and abs(hi[0] - 0.78) < 0.005
              and abs(lo[1] + 3.65) < 0.01 and abs(hi[1] + 1.60) < 0.01
              and abs(lo[2] - 0.72) < 0.005 and abs(hi[2] - 1.17) < 0.005,
              "(%.2f,%.2f,%.2f)->(%.2f,%.2f,%.2f)" % (
                  lo[0], lo[1], lo[2], hi[0], hi[1], hi[2]))
        bg = obs.get("Cylinder_008")
        if bg is not None and bg.type == "MESH":
            blo, bhi = wbbox(bg)
            check("board-clearance", lo[2] - bhi[2] > 0.03,
                  "gap=%.3f" % (lo[2] - bhi[2]))
        else:
            check("board-clearance", False, "no bogie")
    else:
        check("board-bbox", False, "missing")
    dart = obs.get("Cylinder_021")
    if dart is not None and dart.type == "MESH":
        lo, hi = wbbox(dart)
        cx = (lo[0] + hi[0]) * 0.5
        check("dart-at-door", -3.90 <= lo[1] and hi[1] <= -3.55
              and abs(cx) < 0.15, "")
    else:
        check("dart-at-door", False, "missing")
    meshes = [o.name for o in scn.objects
              if o.type == "MESH" and o.name not in RIG_NAMES]
    check("cube001-absent", "Cube.001" not in meshes, "")
    val = obs.get("Cube_009")
    if val is not None and val.type == "MESH":
        mats = [m.name if m else None for m in val.data.materials]
        bad = [p.index for p in val.data.polygons
               if (mats[p.material_index] if p.material_index < len(mats)
                   else None) != "Black_001.009"]
        check("valance-black", not bad, "nonblack=%s" % bad)
    else:
        check("valance-black", False, "missing")
    for nm in ("Plane_008", "Plane_010"):
        o = obs.get(nm)
        try:
            ds = o.data.show_double_sided if o is not None else False
        except Exception:
            ds = False
        check("window-double-sided-" + nm, bool(ds),
              "missing" if o is None else "")

    ok = all(c["ok"] for c in checks)
    with open(out, "w") as f:
        f.write(json.dumps({"file": bpy.data.filepath,
                            "result": "PASS" if ok else "FAIL",
                            "checks": checks}, indent=1, sort_keys=True))
    print("B12_ASSERT_%s %s" % ("PASS" if ok else "FAIL", out))


main()
