# s69_apply_humanfix.py -- replicate ger-s69-ww1-human-fix.blend onto a variant.
#
# Blender 2.79 headless. The human fix is a whole-model re-pose that no
# uniform op can reproduce, so this script replays its END STATE per object:
# every shared mesh object is mapped (translate+scale, rotation forbidden) to
# the human-fix world bbox; Cube_002 and the 12 Splasher_* bands are deleted;
# Cylinder_022 (mesh-edited in the human fix) and Cube.001 (added valance)
# are appended from the human-fix file; Cube_009 takes the frame body colour;
# buffer-beam front faces get a DECOUPLED vermillion definition (rods and
# beams must never share one material datablock again).
#
# Invocation:
#   blender.exe -b <target.blend> -P s69_apply_humanfix.py -- <humanfix.blend> <out.blend> [--inplace] [--keep-letters]
#
# --keep-letters skips the boiler-flank lettering-plate deletion. Default
# deletes the 8 plates: they still float ~0.33 off the barrel in the human
# fix (measured, not judged), so this delta is explicit and revertible.
# Guards: absolute paths only, .blend output only, no source overwrite
# without --inplace.

import bpy
import json
import os
import sys
from mathutils import Vector, Matrix

RIG_NAMES = ("Camera", "Sphere", "Sun", "Lamp")
# Cylinder_025 (transplant wrapper band) was deleted in the human fix;
# Plane_016 (empty mesh) is already gone from cleaned blends. Both are
# tolerated as already-gone so the script stays robust across variants.
DELETE_ALWAYS = ("Cube_002", "Cylinder_025", "Plane_016")
DELETE_SPLASH = ("Splasher_arch_ax0_L", "Splasher_arch_ax0_R",
                 "Splasher_arch_ax1_L", "Splasher_arch_ax1_R",
                 "Splasher_arch_ax2_L", "Splasher_arch_ax2_R",
                 "Splasher_edge_ax0_L", "Splasher_edge_ax0_R",
                 "Splasher_edge_ax1_L", "Splasher_edge_ax1_R",
                 "Splasher_edge_ax2_L", "Splasher_edge_ax2_R")
# All 12 text-associated plates: the 8 boiler-flank floaters plus the 4
# cab-floor plates (014.001/015/019/020), which carry initials+number at
# cab-floor level and project onto the barrel as boiler text in game views.
# Tier-1 puts initials on the (absent) tender and the number mid-cab-sheet;
# cab-side number plates are explicit future new work, not improvisation.
DELETE_LETTERS = ("Cube_014.001", "Cube_015", "Cube_016", "Cube_016.001",
                  "Cube_017", "Cube_017.001", "Cube_018", "Cube_018.001",
                  "Cube_019", "Cube_020", "Cube_021", "Cube_021.001")
APPEND_OBJS = ("Cylinder_022", "Cube.001")
BEAM_OBJ = "Cube_010"
VALANCE_OBJ = "Cube_009"
FRAME_OBJ = "Cube_003"


def fail(msg):
    print("HUMANFIX_ERROR: " + msg)
    sys.exit(2)


def script_args():
    a = list(sys.argv)
    if "--" in a:
        return a[len(a) - a[::-1].index("--"):]
    return []


def wbbox(ob):
    ws = [ob.matrix_world * Vector(c) for c in ob.bound_box]
    lo = [min(v[i] for v in ws) for i in range(3)]
    hi = [max(v[i] for v in ws) for i in range(3)]
    return lo, hi


def snapshot(scn):
    out = {}
    for o in scn.objects:
        if o.type != "MESH" or o.name in RIG_NAMES:
            continue
        lo, hi = wbbox(o)
        out[o.name] = {"bbox": (lo, hi), "npol": len(o.data.polygons),
                       "mats": [m.name for m in o.data.materials if m]}
    return out


def snapshot_mats():
    out = {}
    for m in bpy.data.materials:
        try:
            d = tuple(m.diffuse_color)
        except Exception:
            continue
        out[m.name] = {"diffuse": d, "spec": m.specular_intensity}
    return out


def map_to_target(ob, tlo, thi, rep):
    clo, chi = wbbox(ob)
    # World-space AABB mapping is exact for any matrix (rotation included);
    # the post-condition below guarantees the result. Rotation is recorded
    # because non-uniform scale composed with it can shear the mesh.
    r = ob.matrix_world.to_3x3()
    for i in range(3):
        for j in range(3):
            if i != j and abs(r[i][j]) > 1e-4:
                rep.setdefault("warn_rotation", []).append(ob.name)
                break
    s = []
    for i in range(3):
        cs, ts = chi[i] - clo[i], thi[i] - tlo[i]
        if cs < 1e-9:
            if abs(ts) > 1e-6:
                fail("zero-size axis grows on %s" % ob.name)
            s.append(1.0)
        else:
            s.append(ts / cs)
    T = [tlo[i] - s[i] * clo[i] for i in range(3)]
    M = Matrix(((s[0], 0, 0, T[0]), (0, s[1], 0, T[1]),
                (0, 0, s[2], T[2]), (0, 0, 0, 1)))
    ob.matrix_world = M * ob.matrix_world
    scn = bpy.context.scene
    scn.update()
    glo, ghi = wbbox(ob)
    for i in range(3):
        if abs(glo[i] - tlo[i]) > 2e-3 or abs(ghi[i] - thi[i]) > 2e-3:
            fail("map missed on %s" % ob.name)


def main():
    args = script_args()
    flags = [a for a in args if a.startswith("--")]
    rest = [a for a in args if a not in flags]
    inplace = "--inplace" in flags
    keep_letters = "--keep-letters" in flags
    if len(rest) != 2:
        fail("need <humanfix.blend> <out.blend>")
    hf_path, out = rest
    for p in (hf_path, out):
        if not os.path.isabs(p):
            fail("path must be absolute: " + p)
    if not out.lower().endswith(".blend"):
        fail("refusing non-.blend output: " + out)
    tgt_path = bpy.data.filepath
    if (not inplace and os.path.normcase(os.path.abspath(out)) ==
            os.path.normcase(os.path.abspath(tgt_path))):
        fail("refusing to overwrite source (pass --inplace): " + out)

    bpy.ops.wm.open_mainfile(filepath=hf_path)
    scn = bpy.context.scene
    scn.layers = [True] * len(scn.layers)
    scn.update()
    tgt = snapshot(scn)
    tgt_mats = snapshot_mats()

    bpy.ops.wm.open_mainfile(filepath=tgt_path)
    scn = bpy.context.scene
    scn.layers = [True] * len(scn.layers)
    scn.update()
    rep = {"mapped": [], "deleted": [], "appended": [], "warn_npol": []}

    cur = snapshot(scn)
    dels = set(DELETE_ALWAYS) | set(DELETE_SPLASH)
    if not keep_letters:
        dels |= set(DELETE_LETTERS)
    # Deletion is idempotent: already-gone is recorded, not an error.
    # Divergence is still caught by the extra/missing object checks below.
    for nm in sorted(dels):
        ob = bpy.data.objects.get(nm)
        if ob is None:
            rep["deleted"].append(nm + "(already-gone)")
            continue
        bpy.data.objects.remove(ob, do_unlink=True)
        rep["deleted"].append(nm)
    scn.update()

    # Floating text objects (FONT) are boiler-flank/cab text contradicting
    # tier-1 in every file that has them; cab numbers are future deliberate
    # work. Deleted unconditionally and recorded with bodies.
    for o in list(scn.objects):
        if o.type == "FONT":
            try:
                body = o.data.body.replace("\n", "/")
            except Exception:
                body = "?"
            rep["deleted"].append("FONT %s body=%s" % (o.name, body))
            bpy.data.objects.remove(o, do_unlink=True)
    scn.update()

    cur_names = set(o.name for o in scn.objects
                    if o.type == "MESH" and o.name not in RIG_NAMES)
    tgt_names = set(tgt) - dels
    for nm in sorted(cur_names - tgt_names):
        fail("target has extra object not in human fix: " + nm)
    for nm in sorted(tgt_names - cur_names - set(APPEND_OBJS)):
        fail("target missing object present in human fix: " + nm)

    for nm in sorted(tgt_names - set(APPEND_OBJS)):
        ob = bpy.data.objects[nm]
        (tlo, thi) = tgt[nm]["bbox"]
        if len(ob.data.polygons) != tgt[nm]["npol"]:
            rep["warn_npol"].append(
                "%s npol %d vs human-fix %d" % (
                    nm, len(ob.data.polygons), tgt[nm]["npol"]))
        map_to_target(ob, tlo, thi, rep)
        rep["mapped"].append(nm)
    scn.update()

    # 2.79 API: libraries.load (load_from is 2.80+).
    # Idempotent: objects already present with identical bbox+npol are left
    # in place; differing ones are dropped so the append replaces them.
    rep["replaced"] = []
    rep["append_skipped"] = []
    pending = []
    for n in APPEND_OBJS:
        ex = bpy.data.objects.get(n)
        if ex is not None and ex.type == "MESH" and n in tgt:
            (atlo, athi) = tgt[n]["bbox"]
            elo, ehi = wbbox(ex)
            ok = len(ex.data.polygons) == tgt[n]["npol"]
            for i in range(3):
                ok = (ok and abs(elo[i] - atlo[i]) < 2e-3
                      and abs(ehi[i] - athi[i]) < 2e-3)
            if ok:
                rep["append_skipped"].append(n)
                continue
            em = ex.data
            bpy.data.objects.remove(ex, do_unlink=True)
            if em.users == 0:
                bpy.data.meshes.remove(em)
            rep["replaced"].append(n)
        pending.append(n)
    with bpy.data.libraries.load(hf_path, link=False) as (df, dt):
        dt.objects = [n for n in df.objects if n in pending]
    import re as _re
    appended = []
    for ob in dt.objects:
        if ob is None:
            fail("append failed from human fix")
        scn.objects.link(ob)
        arr = [False] * 20
        arr[0] = True
        ob.layers = arr
        rep["appended"].append(ob.name)
        appended.append(ob)
    scn.update()

    # Appending duplicates datablocks (2.79 strips the old numeric suffix:
    # Black_001.009 arrives as Black_001.000). Duplicates must not survive:
    # remap every appended slot by index onto the exact material name the
    # object carries in the human fix, asserting value equality.
    rep["merged"] = []
    for ob in appended:
        want = tgt[ob.name]["mats"]
        slots = list(ob.data.materials)
        if len(slots) != len(want):
            fail("slot count mismatch on appended %s" % ob.name)
        for i, m in enumerate(slots):
            if m is None or m.name == want[i]:
                continue
            canon = bpy.data.materials.get(want[i])
            if canon is None:
                fail("canonical material missing in target: " + want[i])
            for a, b in zip(tuple(m.diffuse_color), tuple(canon.diffuse_color)):
                if abs(a - b) > 1e-3:
                    fail("duplicate %s differs from %s, refusing merge"
                         % (m.name, want[i]))
            ob.data.materials[i] = canon
            rep["merged"].append("%s->%s" % (m.name, want[i]))
    for m in list(bpy.data.materials):
        if _re.match(r"^(.*)\.(\d{3})$", m.name) and m.users == 0:
            bpy.data.materials.remove(m)
    scn.update()

    black = bpy.data.materials.get("Black_001.009")
    bvals = (tuple(round(v, 3) for v in black.diffuse_color)
             if black is not None else None)
    # Functionally black = no strong channel (dark grey 0.1 accepted).
    if black is None or max(black.diffuse_color) > 0.25:
        fail("Black_001.009 missing or not black: " + str(bvals))
    # Restore Vermillion.009 from the human fix (past sessions blackened
    # the shared definition; the human fix restored red 0.7,0.14,0.14).
    # Livery colours (MainColour*) are NEVER copied between liveries.
    hv = tgt_mats.get("Vermillion.009")
    if hv is None or not (hv["diffuse"][0] > 0.4 and hv["diffuse"][1] < 0.25
                          and hv["diffuse"][2] < 0.25):
        fail("human fix has no red Vermillion.009 to restore from")
    verm = bpy.data.materials.get("Vermillion.009")
    if verm is None:
        fail("target lacks Vermillion.009")
    rep["verm_restored"] = {
        "was": [round(v, 3) for v in verm.diffuse_color],
        "now": [round(v, 3) for v in hv["diffuse"]]}
    verm.diffuse_color = hv["diffuse"][:3]
    verm.specular_intensity = hv["spec"]
    rep["rods_black"] = round(sum(black.diffuse_color), 3)
    rep["beam_src_red"] = [round(v, 3) for v in verm.diffuse_color]

    beam = bpy.data.objects.get(BEAM_OBJ)
    if beam is None:
        fail("beam object missing: " + BEAM_OBJ)
    nb = bpy.data.materials.get("VermillionBeam")
    if nb is None:
        nb = bpy.data.materials.new("VermillionBeam")
        nb.diffuse_color = verm.diffuse_color[:]
        nb.specular_intensity = verm.specular_intensity
    if nb.name not in [m.name if m else None for m in beam.data.materials]:
        beam.data.materials.append(nb)
    bi = [m.name if m else None for m in beam.data.materials].index(nb.name)
    blo, bhi = wbbox(beam)
    n = 0
    for p in beam.data.polygons:
        w = beam.matrix_world * p.center
        if w[1] < blo[1] + 0.05:
            p.material_index = bi
            n += 1
    rep["beam_faces"] = n

    frame = bpy.data.objects.get(FRAME_OBJ)
    body = None
    for m in (frame.data.materials if frame else []):
        if m and "MainColour" in m.name:
            body = m
            break
    if body is None:
        fail("no MainColour material on " + FRAME_OBJ)
    val = bpy.data.objects.get(VALANCE_OBJ)
    if val is None:
        fail("valance object missing: " + VALANCE_OBJ)
    if body.name not in [m.name if m else None for m in val.data.materials]:
        val.data.materials.append(body)
    vi = [m.name if m else None for m in val.data.materials].index(body.name)
    for p in val.data.polygons:
        p.material_index = vi
    rep["valance_mat"] = body.name

    nf = 0
    for o in scn.objects:
        if o.type != "MESH" or o.name in RIG_NAMES:
            continue
        for p in o.data.polygons:
            if p.use_smooth:
                p.use_smooth = False
                nf += 1
    rep["flattened"] = nf

    bpy.ops.wm.save_as_mainfile(filepath=out)
    if not os.path.isfile(out):
        fail("save produced no file: " + out)
    print("HUMANFIX_JSON " + json.dumps(rep, sort_keys=True))
    print("HUMANFIX_OK wrote " + out)


main()
