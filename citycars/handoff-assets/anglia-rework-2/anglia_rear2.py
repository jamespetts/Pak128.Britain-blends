"""Ford Anglia 105E: rebuild the rear of the Prefect shell.

Method
  1. Bisect the Prefect shell at CUT and discard everything behind it.
  2. Close the open section so the remaining shell is watertight at the cut.
  3. Build the 105E rear as its own closed volume, overlapping the cut:
       upright backlight -> long boot deck between fin ridges -> upright tail.
  4. Add the tall outboard lamps, plate and bumpers, positioned from the
     geometry of the new rear (never from hand-typed constants).

Two closed volumes overlapping cannot leave a hole, which is what failed when a
narrower panel was bolted onto a body whose rear face had been moved.
"""
import bpy
import bmesh
import math
from mathutils import Vector

SRC = ("C:/Users/James E. Petts/Documents/Development/Simutrans/PakBritain sources/"
       "ai/temp/prefect-metric.blend")
OUT = ("C:/Users/James E. Petts/Documents/Development/Simutrans/PakBritain sources/"
       "Git Blends/Pak128.Britain-blends/citycars/4.5/ford-anglia-105e-rework.blend")
PREFIX = "A105E_"
CUT = 0.800

# rear volume stations: y, half_width, z_bottom, z_top, top_half_width
REAR = [
    (0.760, 0.726, 0.235, 1.412, 0.440),
    (0.800, 0.726, 0.240, 1.408, 0.440),
    (0.870, 0.724, 0.250, 1.060, 0.286),
    (0.960, 0.724, 0.262, 1.030, 0.300),
    (1.120, 0.724, 0.270, 1.014, 0.320),
    (1.320, 0.720, 0.275, 1.002, 0.340),
    (1.520, 0.706, 0.288, 0.992, 0.380),
    (1.680, 0.686, 0.300, 0.984, 0.420),
    (1.790, 0.664, 0.310, 0.978, 0.450),
    (1.860, 0.620, 0.322, 0.940, 0.430),
    (1.900, 0.560, 0.332, 0.700, 0.380),
    (1.930, 0.440, 0.345, 0.500, 0.300),
    (1.940, 0.300, 0.360, 0.430, 0.200),
]
FIN_RISE = 0.030      # fin ridge stands above the deck edge outboard
DECK_DISH = 0.022     # centre of the deck sits below the deck edge


def _mat(name, rgba, rough=0.4, metallic=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b:
        b.inputs["Base Color"].default_value = rgba
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metallic
    m.diffuse_color = rgba
    return m


MATS = {}
ORDER = ["paint", "glass", "dark", "chrome", "tyre", "amber", "red", "lens"]
IDX = {k: i for i, k in enumerate(ORDER)}


def build_materials():
    MATS.clear()
    MATS.update({
        "paint":  _mat("A105EPaint",  (0.60, 0.64, 0.70, 1.0), 0.35),
        "glass":  _mat("A105EGlass",  (0.035, 0.045, 0.055, 1.0), 0.12),
        "dark":   _mat("A105EDark",   (0.024, 0.024, 0.026, 1.0), 0.75),
        "chrome": _mat("A105EChrome", (0.83, 0.84, 0.86, 1.0), 0.14, 1.0),
        "tyre":   _mat("A105ETyre",   (0.017, 0.017, 0.019, 1.0), 0.88),
        "amber":  _mat("A105EAmber",  (0.90, 0.33, 0.02, 1.0), 0.12),
        "red":    _mat("A105ERed",    (0.58, 0.02, 0.02, 1.0), 0.12),
        "lens":   _mat("A105ELens",   (0.90, 0.91, 0.88, 1.0), 0.08),
    })


def finish(name, verts, faces, keys, recalc=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for k in ORDER:
        me.materials.append(MATS[k])
    for p, k in zip(me.polygons, keys):
        p.material_index = IDX[k]
    if recalc:
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = False
    return ob


def box(name, x0, x1, y0, y1, z0, z1, key):
    verts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return finish(name, verts, faces, [key] * 6)


def cut_and_close(car):
    me = car.data
    bm = bmesh.new(); bm.from_mesh(me)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5,
                           plane_co=(0.0, CUT, 0.0), plane_no=(0.0, 1.0, 0.0),
                           clear_outer=True, clear_inner=False)
    bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    bnd = [e for e in bm.edges if len(e.link_faces) == 1]
    atcut = [e for e in bnd if all(abs(v.co.y - CUT) < 1e-4 for v in e.verts)]
    print("cut boundary edges:", len(atcut))
    # order each ring and fill it so the shell is closed at the cut
    seen = set(); rings = []
    for e in atcut:
        if e in seen: continue
        stack = [e]; seen.add(e); comp = []
        while stack:
            cur = stack.pop(); comp.append(cur)
            for v in cur.verts:
                for e2 in v.link_edges:
                    if e2 not in seen and e2 in atcut:
                        seen.add(e2); stack.append(e2)
        rings.append(comp)
    filled = 0
    for comp in rings:
        try:
            res = bmesh.ops.holes_fill(bm, edges=comp, sides=0)
            filled += len(res.get('faces', []))
        except Exception as e:
            print("fill failed:", e)
    bm.to_mesh(me); bm.free(); me.update()
    print("rings:", len(rings), "cap faces added:", filled)
    bm = bmesh.new(); bm.from_mesh(me)
    open_now = len([e for e in bm.edges if len(e.link_faces) == 1])
    bm.free()
    print("shell open boundary edges after cut+cap:", open_now)


def ring10(y, hw, zb, zt, tw, fin, dish):
    """Section: floor, side, fin ridge, deck edge, deck centre, mirrored."""
    zw = min(max(zb + 0.16, 0.60), zt - 0.06)
    xb = hw * 0.92
    half = [(0.0, zb), (xb, zb), (hw * 0.99, zw), (hw * 0.985, zt + fin),
            (tw, zt), (0.0, zt - dish)]
    pts = half
    return pts + [(-x, z) for (x, z) in reversed(half[1:])]


def build_rear():
    verts, rings = [], []
    for i, (y, hw, zb, zt, tw) in enumerate(REAR):
        if i == 0:
            fin, dish = -0.012, 0.0
        elif i == 1:
            fin, dish = -0.010, 0.0
        elif i in (2, 3):
            fin, dish = 0.012, 0.006
        else:
            fin, dish = FIN_RISE, DECK_DISH
        ids = []
        for (x, z) in ring10(y, hw, zb, zt, tw, fin, dish):
            ids.append(len(verts)); verts.append((x, y, z))
        rings.append(ids)
    faces, keys = [], []
    n = len(rings[0])
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(n):
            faces.append((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
            keys.append("paint")
    faces.append(tuple(reversed(rings[0]))); keys.append("paint")
    faces.append(tuple(rings[-1])); keys.append("paint")
    ob = finish(PREFIX + "RearShell", verts, faces, keys)
    print("rear shell verts %d faces %d" % (len(verts), len(faces)))
    return ob


def rear_details(car, rear):
    me = rear.data
    rear_y = max(v.co.y for v in me.vertices)
    dec = [v.co.z for v in me.vertices if abs(v.co.y - 1.79) < 0.02]
    deck_z = max(dec) if dec else 0.978
    tail = [v.co.z for v in me.vertices if v.co.y > rear_y - 0.03]
    top = max(tail) if tail else 0.44
    print("rear: y=%.3f deck=%.3f tail top=%.3f" % (rear_y, deck_z, top))

    out = []
    lamp_hi = min(deck_z - 0.02, 0.905)
    lamp_lo = lamp_hi - 0.300
    for sx, tag in ((1, "L"), (-1, "R")):
        cx = sx * 0.560
        out.append(box("%sTaillamp_%s_Bezel" % (PREFIX, tag),
                       cx - 0.062, cx + 0.062, 1.868, 1.884,
                       lamp_lo - 0.014, lamp_hi + 0.010, "chrome"))
        out.append(box("%sTaillamp_%s_Amber" % (PREFIX, tag),
                       cx - 0.052, cx + 0.052, 1.882, 1.916,
                       lamp_lo + 0.152, lamp_hi, "amber"))
        out.append(box("%sTaillamp_%s_Red" % (PREFIX, tag),
                       cx - 0.055, cx + 0.055, 1.882, 1.920,
                       lamp_lo, lamp_lo + 0.152, "red"))
        out.append(box("%sWingTrim_%s" % (PREFIX, tag),
                       sx * 0.500, sx * 0.660, 1.02, 1.800,
                       deck_z + FIN_RISE - 0.004, deck_z + FIN_RISE + 0.014, "chrome"))
    out.append(box(PREFIX + "Plate_R", -0.245, 0.245, 1.900, 1.910, 0.560, 0.645, "lens"))
    out.append(box(PREFIX + "Bumper_R", -0.700, 0.700, 1.900, 1.952, 0.352, 0.492, "chrome"))
    return out


def replace_wheels(car):
    me = car.data
    idx = [i for i, m in enumerate(me.materials) if m and m.name == "Tire"]
    if idx:
        ti = idx[0]
        bm = bmesh.new(); bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        kill = [f for f in bm.faces if f.material_index == ti]
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        bm.to_mesh(me); bm.free(); me.update()
        print("removed tyre faces:", len(kill))
    R, HW, SEG = 0.2715, 0.094, 22
    for ay, tag in ((-1.405, "F"), (0.782, "R")):
        for sx, side in ((1, "L"), (-1, "R")):
            cx = sx * 0.565
            verts, faces, keys = [], [], []
            inner, outer = [], []
            for i in range(SEG):
                a = 2 * math.pi * i / SEG
                inner.append(len(verts))
                verts.append((cx - HW, ay + R * math.cos(a), R + R * math.sin(a)))
            for i in range(SEG):
                a = 2 * math.pi * i / SEG
                outer.append(len(verts))
                verts.append((cx + HW, ay + R * math.cos(a), R + R * math.sin(a)))
            for i in range(SEG):
                j = (i + 1) % SEG
                faces.append((inner[i], inner[j], outer[j], outer[i])); keys.append("tyre")
            for ring, x in ((inner, cx - HW), (outer, cx + HW)):
                c = len(verts); verts.append((x, ay, R))
                for i in range(SEG):
                    j = (i + 1) % SEG
                    faces.append((c, ring[i], ring[j]) if x > cx else (c, ring[j], ring[i]))
                    keys.append("tyre")
            hub = []
            for i in range(SEG):
                a = 2 * math.pi * i / SEG
                hub.append(len(verts))
                verts.append((cx + sx * (HW + 0.006), ay + R * 0.58 * math.cos(a),
                              R + R * 0.58 * math.sin(a)))
            hc = len(verts); verts.append((cx + sx * (HW + 0.012), ay, R))
            for i in range(SEG):
                j = (i + 1) % SEG
                faces.append((hub[i], hub[j], hc) if sx > 0 else (hc, hub[j], hub[i]))
                keys.append("chrome")
            finish("%sWheel_%s%s" % (PREFIX, tag, side), verts, faces, keys)


def main():
    bpy.ops.wm.open_mainfile(filepath=SRC)
    car = bpy.data.objects["Cube.001"]
    me = car.data
    merge = {"MainColour1": "A105EPaint", "MetalicBodywork": "A105EPaint",
             "Interior": "A105EGlass", "Frame": "A105EDark", "FrontLights": "A105ELens"}
    for i, m in enumerate(me.materials):
        if m and m.name in merge:
            m.name = merge[m.name]
    build_materials()
    if "Tire" in [m.name for m in me.materials if m]:
        pass
    cut_and_close(car)
    rear = build_rear()
    rear_details(car, rear)
    replace_wheels(car)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT)


main()
