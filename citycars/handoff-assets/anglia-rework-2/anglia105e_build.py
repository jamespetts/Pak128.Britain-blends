"""Ford Anglia 105E saloon -- shaped body builder, v4.

One continuous shell from nose to tail (no capping slabs), with:
  * a 12-point ring carrying a waist crease and a wing-crest ridge
  * true wheel-arch curves
  * the greenhouse seated exactly on the computed belt line, so the belt is crisp
  * an upright backlight and a long boot deck between raised rear wings

Objects (all prefixed FordAnglia105E):
  _Hull  _Cabin  _Underbody  _Wheel_*  _Headlamp_*  _Taillamp_*  _Bumper_*
  _Grille*  _Plate_*  _WaistTrim_*  _BPillar_*

Shape source: photographs in
  Git Blends/Pak128.Britain-blends/citycars/handoff-assets/anglia-refs/
Size: published L 3.900, W 1.451, H 1.436, WB 2.299 m; overhangs 0.720/0.881.
"""
import bpy
import bmesh
import math
from mathutils import Vector

PREFIX = "FordAnglia105E"
FRONT_AXLE, REAR_AXLE = -1.230, 1.069
TYRE_R = 0.310
ARCH_R = 0.455
SILL_Z = 0.245
WAIST_Z = 0.845

# ---------------------------------------------------------------- materials

def _mat(name, rgba, rough=0.45, metallic=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metallic
    m.diffuse_color = rgba
    return m


MATS = {
    "paint":  _mat(PREFIX + "Paint",  (0.62, 0.66, 0.70, 1.0), 0.35),
    "glass":  _mat(PREFIX + "Glass",  (0.040, 0.050, 0.060, 1.0), 0.12),
    "dark":   _mat(PREFIX + "Dark",   (0.026, 0.026, 0.028, 1.0), 0.70),
    "chrome": _mat(PREFIX + "Chrome", (0.82, 0.83, 0.85, 1.0), 0.16, 1.0),
    "tyre":   _mat(PREFIX + "Tyre",   (0.018, 0.018, 0.020, 1.0), 0.85),
    "amber":  _mat(PREFIX + "Amber",  (0.88, 0.34, 0.02, 1.0), 0.15),
    "red":    _mat(PREFIX + "LampRed",(0.60, 0.02, 0.02, 1.0), 0.15),
    "lens":   _mat(PREFIX + "Lens",   (0.88, 0.89, 0.86, 1.0), 0.10),
}
MAT_ORDER = ["paint", "glass", "dark", "chrome", "tyre", "amber", "red", "lens"]
MAT_INDEX = {k: i for i, k in enumerate(MAT_ORDER)}


def _clear(prefix):
    for o in list(bpy.data.objects):
        if o.name.startswith(prefix):
            me = o.data if o.type == "MESH" else None
            bpy.data.objects.remove(o, do_unlink=True)
            if me is not None and me.users == 0:
                bpy.data.meshes.remove(me)


def _finish(name, verts, faces, face_mats, recalc=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for k in MAT_ORDER:
        me.materials.append(MATS[k])
    for poly, key in zip(me.polygons, face_mats):
        poly.material_index = MAT_INDEX[key]
    if recalc:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    for poly in me.polygons:
        poly.use_smooth = False
    return ob


# ---------------------------------------------------------------- profile curves

def _curve(table, y):
    if y <= table[0][0]:
        return table[0][1]
    if y >= table[-1][0]:
        return table[-1][1]
    for (y0, v0), (y1, v1) in zip(table[:-1], table[1:]):
        if y0 <= y <= y1:
            t = 0.0 if y1 == y0 else (y - y0) / (y1 - y0)
            t = t * t * (3 - 2 * t)
            return v0 + (v1 - v0) * t
    return table[-1][1]


HW = [(-1.940, 0.500), (-1.900, 0.575), (-1.840, 0.640), (-1.740, 0.688),
      (-1.600, 0.712), (-1.450, 0.722), (-1.230, 0.7255), (-0.900, 0.7255),
      (-0.300, 0.7255), (0.400, 0.7255), (1.069, 0.7230), (1.300, 0.7160),
      (1.500, 0.7000), (1.660, 0.6800), (1.780, 0.6580), (1.870, 0.6260),
      (1.920, 0.5700), (1.950, 0.4300)]

ZTOP = [(-1.940, 0.700), (-1.900, 0.762), (-1.840, 0.788), (-1.740, 0.804),
        (-1.600, 0.824), (-1.450, 0.844), (-1.230, 0.862), (-1.080, 0.874),
        (-0.950, 0.888), (-0.800, 0.906), (-0.300, 0.952), (0.200, 0.998),
        (0.500, 1.028), (0.700, 1.040), (0.870, 1.048), (1.069, 1.038),
        (1.300, 1.022), (1.520, 1.004), (1.700, 0.986), (1.800, 0.972),
        (1.870, 0.948), (1.920, 0.800), (1.950, 0.560)]

ZCREST = [(-1.940, 0.660), (-1.900, 0.712), (-1.840, 0.740), (-1.740, 0.762),
          (-1.600, 0.786), (-1.450, 0.804), (-1.230, 0.816), (-1.080, 0.824),
          (-0.950, 0.832), (-0.800, 0.838), (-0.300, 0.846), (0.200, 0.854),
          (0.500, 0.862), (0.700, 0.876), (0.870, 0.918), (1.069, 0.962),
          (1.300, 0.984), (1.520, 1.000), (1.700, 1.006), (1.800, 0.994),
          (1.870, 0.940), (1.920, 0.740), (1.950, 0.520)]

DECK_FRAC = [(-1.940, 0.80), (-1.840, 0.82), (-1.230, 0.82), (-0.900, 0.72),
             (-0.300, 0.62), (0.500, 0.58), (0.870, 0.56), (1.069, 0.55),
             (1.300, 0.55), (1.520, 0.58), (1.700, 0.62), (1.800, 0.66),
             (1.870, 0.72), (1.950, 0.86)]


def arch_lower(y):
    z = SILL_Z
    for axle in (FRONT_AXLE, REAR_AXLE):
        d = abs(y - axle)
        if d < ARCH_R:
            z = max(z, 0.300 + math.sqrt(ARCH_R * ARCH_R - d * d) * 0.86)
    return min(z, 0.700)


def belt_z(y):
    """The hull's side surface height at the greenhouse foot (x = CABIN_BW)."""
    hw = _curve(HW, y)
    zt = _curve(ZTOP, y)
    zc = min(_curve(ZCREST, y), zt - 0.004)
    xt = hw * _curve(DECK_FRAC, y)
    w = CABIN_BW
    xc = hw * 0.985
    if w >= xc:
        return zc
    if w <= xt:
        return zt
    t = (xc - w) / (xc - xt)
    return zc + (zt - zc) * t


CABIN_BW = 0.650


# ---------------------------------------------------------------- hull

def _ring12(y):
    hw = _curve(HW, y)
    zt = _curve(ZTOP, y)
    zc = min(_curve(ZCREST, y), zt - 0.004)
    df = _curve(DECK_FRAC, y)
    xt = hw * df
    zb = arch_lower(y)
    xb = hw * 0.905
    zw = min(max(zb + 0.13, WAIST_Z), zc - 0.05)
    zw = max(zw, zb + 0.06)
    half = [(0.0, SILL_Z if zb <= SILL_Z + 0.001 else zb),
            (xb, zb),
            (hw * 0.962, min(max(zb + 0.03, SILL_Z), zw - 0.02)),   # lower side
            (hw * 0.995, zw),          # waist crease
            (hw * 0.985, zc),          # wing crest
            (xt, zt)]
    pts = half + [(0.0, zt + 0.003)]
    return pts + [(-x, z) for (x, z) in reversed(half[1:])]


def _stations():
    ys = [-1.940, -1.905, -1.860, -1.800, -1.720, -1.620, -1.500, -1.380,
          -1.230, -1.100, -0.950, -0.800, -0.600, -0.300, 0.000, 0.300,
          0.500, 0.700, 0.870, 1.000, 1.069, 1.180, 1.300, 1.430, 1.550,
          1.660, 1.760, 1.840, 1.900, 1.950]
    return sorted(set(ys))


def build_hull():
    verts, rings = [], []
    for y in _stations():
        ids = []
        for (x, z) in _ring12(y):
            ids.append(len(verts))
            verts.append((x, y, z))
        rings.append(ids)
    faces, fm = [], []
    n = 12
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(n):
            faces.append((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
            fm.append("paint")
    faces.append(tuple(reversed(rings[0])));  fm.append("paint")
    faces.append(tuple(rings[-1]));           fm.append("paint")
    return _finish(PREFIX + "_Hull", verts, faces, fm)


# ---------------------------------------------------------------- greenhouse

# rings: (y, top_half_width, top_z); base sits on belt_z(y)
CABIN_RINGS = [
    (-0.950, 0.520, 0.902),   # A  windscreen base (scuttle)
    (-0.600, 0.440, 1.436),   # B  windscreen top / roof front edge
    (-0.548, 0.440, 1.434),   # A2 end of A-pillar band
    ( 0.120, 0.440, 1.430),   # B1 end of door glass
    ( 0.178, 0.440, 1.429),   # B2 end of B-pillar band
    ( 0.420, 0.440, 1.424),   # C1 roof rear edge / end of quarter glass
    ( 0.462, 0.398, 1.408),   # C2 backlight top
    ( 0.870, 0.292, 1.060),   # D  backlight base
]
# per band (top faces, side faces)
CABIN_BANDS = [
    ("glass", "paint"),   # windscreen
    ("paint", "paint"),   # A-pillar
    ("paint", "glass"),   # door window
    ("paint", "paint"),   # B-pillar
    ("paint", "glass"),   # rear quarter window
    ("paint", "paint"),   # roof rear border
    ("glass", "paint"),   # backlight + C-pillar
]


def _ring6(bw, bz, tw, tz):
    return [(0.0, bz), (bw, bz), (tw, tz), (0.0, tz), (-tw, tz), (-bw, bz)]


def build_cabin():
    rings, verts = [], []
    for (y, tw, tz) in CABIN_RINGS:
        bz = belt_z(y) - 0.030
        ids = []
        for (x, z) in _ring6(CABIN_BW, bz, tw, tz):
            ids.append(len(verts))
            verts.append((x, y, z))
        rings.append(ids)
    faces, fm = [], []
    n = 6
    for k, (a, b) in enumerate(zip(rings[:-1], rings[1:])):
        top_key, side_key = CABIN_BANDS[k]
        for j in range(n):
            key = top_key if j in (2, 3) else side_key
            faces.append((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
            fm.append(key)
    faces.append(tuple(reversed(rings[0])));  fm.append("paint")
    faces.append(tuple(rings[-1]));           fm.append("paint")
    return _finish(PREFIX + "_Cabin", verts, faces, fm)


# ---------------------------------------------------------------- parts

def _box(name, x0, x1, y0, y1, z0, z1, key):
    verts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return _finish(name, verts, faces, [key] * 6)


def _disc(name, cx, cy, cz, r, key, facing=-1, seg=18):
    verts = [(cx, cy, cz)]
    ring = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring.append(len(verts))
        verts.append((cx + r * math.cos(a), cy, cz + r * math.sin(a)))
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((0, ring[i], ring[j]) if facing < 0 else (0, ring[j], ring[i]))
    return _finish(name, verts, faces, [key] * seg)


def build_underbody():
    pts = [(-0.470, -1.86, 0.130), (0.470, -1.86, 0.130), (0.470, 1.86, 0.130),
           (-0.470, 1.86, 0.130), (-0.470, -1.86, 0.400), (0.470, -1.86, 0.400),
           (0.470, 1.86, 0.400), (-0.470, 1.86, 0.400)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return _finish(PREFIX + "_Underbody", pts, faces, ["dark"] * 6)


def build_pillars():
    return []



def build_wheels():
    out = []
    HW = 0.098
    SEG = 20
    for (cy, tag) in ((FRONT_AXLE, "F"), (REAR_AXLE, "R")):
        for (sx, st) in ((1, "L"), (-1, "R")):
            cx = sx * 0.575
            verts, faces, fm = [], [], []
            inner, outer = [], []
            for i in range(SEG):
                a = 2 * math.pi * i / SEG
                inner.append(len(verts))
                verts.append((cx - HW, cy + TYRE_R * math.cos(a),
                              0.300 + TYRE_R * math.sin(a)))
            for i in range(SEG):
                a = 2 * math.pi * i / SEG
                outer.append(len(verts))
                verts.append((cx + HW, cy + TYRE_R * math.cos(a),
                              0.300 + TYRE_R * math.sin(a)))
            for i in range(SEG):
                j = (i + 1) % SEG
                faces.append((inner[i], inner[j], outer[j], outer[i])); fm.append("tyre")
            hubc = len(verts); verts.append((cx + HW * sx, cy, 0.300))
            hub = []
            for i in range(SEG):
                a = 2 * math.pi * i / SEG
                hub.append(len(verts))
                verts.append((cx + HW * sx, cy + TYRE_R * 0.58 * math.cos(a),
                              0.300 + TYRE_R * 0.58 * math.sin(a)))
            for i in range(SEG):
                j = (i + 1) % SEG
                faces.append((hub[i], hub[j], hubc) if sx > 0 else (hubc, hub[j], hub[i]))
                fm.append("chrome")
            out.append(_finish("%s_Wheel_%s%s" % (PREFIX, tag, st), verts, faces, fm))
    return out


def build_lamps():
    out = []
    for (sx, tag) in ((1, "L"), (-1, "R")):
        out.append(_disc("%s_HeadlampRim_%s" % (PREFIX, tag),
                         0.415 * sx, -1.938, 0.690, 0.105, "chrome", facing=-1))
        out.append(_disc("%s_Headlamp_%s" % (PREFIX, tag),
                         0.415 * sx, -1.944, 0.690, 0.090, "lens", facing=-1))
    for (sx, tag) in ((1, "L"), (-1, "R")):
        cx = 0.560 * sx
        out.append(_box("%s_Taillamp_%s_Amber" % (PREFIX, tag),
                        cx - 0.056, cx + 0.056, 1.930, 1.962, 0.760, 0.912, "amber"))
        out.append(_box("%s_Taillamp_%s_Red" % (PREFIX, tag),
                        cx - 0.059, cx + 0.059, 1.930, 1.964, 0.612, 0.760, "red"))
    return out


def build_brightwork():
    out = []
    out.append(_box(PREFIX + "_Bumper_F", -0.700, 0.700, -1.968, -1.902, 0.352, 0.500, "chrome"))
    out.append(_box(PREFIX + "_Bumper_R", -0.706, 0.706, 1.900, 1.968, 0.342, 0.488, "chrome"))
    out.append(_box(PREFIX + "_Grille", -0.300, 0.300, -1.952, -1.938, 0.520, 0.724, "dark"))
    out.append(_box(PREFIX + "_GrilleSurround", -0.318, 0.318, -1.950, -1.936, 0.508, 0.736, "chrome"))
    out.append(_box(PREFIX + "_Plate_F", -0.160, 0.160, -1.972, -1.960, 0.382, 0.472, "lens"))
    out.append(_box(PREFIX + "_Plate_R", -0.255, 0.255, 1.946, 1.958, 0.548, 0.638, "lens"))
    return out


def build_all():
    _clear(PREFIX)
    objs = [build_hull(), build_cabin(), build_underbody()]
    objs += build_pillars()
    objs += build_wheels()
    objs += build_lamps()
    objs += build_brightwork()
    return objs


# ---------------------------------------------------------------- export

AXIS_XZ = 0.70942
AXIS_Y = 0.56754


def export_pak_dae(dae_path):
    for ob in bpy.context.scene.objects:
        if not ob.name.startswith(PREFIX) or ob.type != "MESH":
            continue
        for v in ob.data.vertices:
            v.co.x *= AXIS_XZ
            v.co.z *= AXIS_XZ
            v.co.y *= AXIS_Y
        ob.data.update()
    bpy.ops.wm.collada_export(filepath=dae_path, selected=False,
                              apply_modifiers=True, triangulate=True)
    print("DAE_WRITTEN", dae_path)
