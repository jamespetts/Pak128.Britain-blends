"""Ford Anglia 105E rear end + solid wheels, built on the Prefect shell.

Operates on ai/temp/prefect-metric.blend (Prefect shell already rescaled to the
105E's published L 3.900 / W 1.451 / H 1.436 m).

What it does
  1. Reshapes the boot deck into the 105E's dished lid between raised wing crests.
  2. Pulls the rear face upright and forward to form the tail panel.
  3. Adds the tall vertical outboard tail lamps, the plate, wing-top bright strips.
  4. Replaces the Prefect's open tyre bands with solid wheels.

Nothing is cut and bridged: the deck and tail are edited on existing vertices.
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

DECK_SRC = 0.898       # the Prefect shell's actual boot-deck height
DECK_Z = 0.985         # target deck height for the 105E
WING_RISE = 0.020      # wings stand this much above the original deck plane
DISH = 0.045           # lid sits this far below the crests at the centreline
TAIL_Y = 1.868         # upright tail panel station
TAIL_BOTTOM = 0.440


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


def reshape_rear(car):
    """Dish the boot lid, raise the wing crests, pull the tail upright."""
    me = car.data
    deck = []
    tail = []
    for v in me.vertices:
        if v.co.y > 1.00 and abs(v.co.z - DECK_Z) < 0.02:
            deck.append(v)
        if v.co.y > 1.80:
            tail.append(v)
    print("deck verts:", len(deck), " tail verts:", len(tail))

    # wings keep their height (and rise); the lid between them drops away
    for v in deck:
        ax = abs(v.co.x)
        if ax > 0.66:
            v.co.z = DECK_Z + WING_RISE
        else:
            t = min(ax / 0.66, 1.0)
            v.co.z = DECK_Z + WING_RISE - DISH * (1.0 - t) ** 1.4

    # tail: bring the rear face forward to TAIL_Y and lift its lower edge
    ymax = max(v.co.y for v in tail) if tail else 1.944
    depth = ymax - 1.75
    for v in tail:
        v.co.y = 1.75 + (v.co.y - 1.75) * ((TAIL_Y - 1.75) / depth)
        if v.co.z < TAIL_BOTTOM:
            v.co.z = TAIL_BOTTOM
    me.update()
    print("tail pulled to y<=%.3f" % max(v.co.y for v in me.vertices))


def replace_wheels(car):
    me = car.data
    ti = [i for i, m in enumerate(me.materials) if m and m.name == "Tire"][0]
    bm = bmesh.new(); bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    kill = [f for f in bm.faces if f.material_index == ti]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(me); bm.free(); me.update()
    print("removed tyre faces:", len(kill))

    R, HW, SEG = 0.2715, 0.094, 22
    made = []
    for ay, tag in ((-1.405, "F"), (0.782, "R")):
        for sx, side in ((1, "L"), (-1, "R")):
            cx = sx * 0.565
            verts, faces, keys = [], [], []
            inner, outer = [], []
            for i in range(SEG):
                a = 2 * math.pi * i / SEG
                yy, zz = ay + R * math.cos(a), R + R * math.sin(a)
                inner.append(len(verts)); verts.append((cx - HW, yy, zz))
            for i in range(SEG):
                a = 2 * math.pi * i / SEG
                yy, zz = ay + R * math.cos(a), R + R * math.sin(a)
                outer.append(len(verts)); verts.append((cx + HW, yy, zz))
            for i in range(SEG):
                j = (i + 1) % SEG
                faces.append((inner[i], inner[j], outer[j], outer[i])); keys.append("tyre")
            # solid sidewalls: full discs on both faces
            for ring, x in ((inner, cx - HW), (outer, cx + HW)):
                c = len(verts); verts.append((x, ay, R))
                for i in range(SEG):
                    j = (i + 1) % SEG
                    if x > cx:
                        faces.append((c, ring[i], ring[j]))
                    else:
                        faces.append((c, ring[j], ring[i]))
                    keys.append("tyre")
            # chrome hub proud of the outer sidewall
            hub = []
            for i in range(SEG):
                a = 2 * math.pi * i / SEG
                hub.append(len(verts))
                verts.append((cx + sx * (HW + 0.006), ay + R * 0.60 * math.cos(a),
                              R + R * 0.60 * math.sin(a)))
            hubc = len(verts); verts.append((cx + sx * (HW + 0.012), ay, R))
            for i in range(SEG):
                j = (i + 1) % SEG
                if sx > 0:
                    faces.append((hub[i], hub[j], hubc))
                else:
                    faces.append((hubc, hub[j], hub[i]))
                keys.append("chrome")
            made.append(finish("%sWheel_%s%s" % (PREFIX, tag, side), verts, faces, keys))
    return made


def add_rear_details(car):
    """Lamps, plate and bumper placed on the shell's own rear face.

    No capping panel is added: the shell's rear face IS the tail panel, so there
    is no seam left open between a bolted-on panel and the body.
    """
    me = car.data
    rear_y = max(v.co.y for v in me.vertices)
    zs = [v.co.z for v in me.vertices if v.co.y > rear_y - 0.02]
    face_top = max(zs) if zs else 0.870
    face_bot = min(zs) if zs else 0.440
    print("rear face y=%.3f  z %.3f..%.3f" % (rear_y, face_bot, face_top))

    out = []
    lamp_hi = min(face_top - 0.004, 0.898)
    lamp_lo = lamp_hi - 0.300
    for sx, tag in ((1, "L"), (-1, "R")):
        cx = sx * 0.565
        out.append(box("%sTaillamp_%s_Bezel" % (PREFIX, tag),
                       cx - 0.062, cx + 0.062, rear_y - 0.002, rear_y + 0.012,
                       lamp_lo - 0.014, lamp_hi + 0.010, "chrome"))
        out.append(box("%sTaillamp_%s_Amber" % (PREFIX, tag),
                       cx - 0.052, cx + 0.052, rear_y + 0.010, rear_y + 0.044,
                       lamp_lo + 0.152, lamp_hi, "amber"))
        out.append(box("%sTaillamp_%s_Red" % (PREFIX, tag),
                       cx - 0.055, cx + 0.055, rear_y + 0.010, rear_y + 0.048,
                       lamp_lo, lamp_lo + 0.152, "red"))
        out.append(box("%sWingTrim_%s" % (PREFIX, tag),
                       sx * 0.636, sx * 0.700, 1.060, rear_y - 0.008,
                       DECK_Z + WING_RISE - 0.006, DECK_Z + WING_RISE + 0.012, "chrome"))

    out.append(box(PREFIX + "Plate_R", -0.250, 0.250, rear_y - 0.002,
                   rear_y + 0.009, 0.545, 0.635, "lens"))
    out.append(box(PREFIX + "Bumper_R", -0.706, 0.706, rear_y + 0.002,
                   rear_y + 0.056, 0.340, 0.486, "chrome"))
    return out


def main():
    bpy.ops.wm.open_mainfile(filepath=SRC)
    car = bpy.data.objects["Cube.001"]
    me = car.data
    print("vehicle materials:", [(i, m.name if m else None) for i, m in enumerate(me.materials)])
    # Give the shell one material the render stage can recolour, and tidy the rest.
    def merge_into(src_names, dst_name):
        idxs = [i for i, m in enumerate(me.materials) if m and m.name in src_names]
        if not idxs:
            print("WARN no material", src_names)
            return
        keep = idxs[0]
        for p in me.polygons:
            if p.material_index in idxs:
                p.material_index = keep
        me.materials[keep].name = dst_name
        for i in idxs[1:]:
            me.materials[i].name = dst_name + "_unused"

    merge_into(("MainColour1", "MetalicBodywork"), "A105EPaint")
    merge_into(("Interior",), "A105EGlass")
    merge_into(("Frame",), "A105EDark")
    merge_into(("FrontLights",), "A105ELens")
    print("after merge:", [(i, m.name if m else None) for i, m in enumerate(me.materials)])
    build_materials()

    bm = bmesh.new(); bm.from_mesh(me)
    before = len([e for e in bm.edges if len(e.link_faces) == 1])
    bm.free()
    print("shell open boundary edges BEFORE rear reshape:", before)
    reshape_rear(car)
    bm = bmesh.new(); bm.from_mesh(me)
    after = len([e for e in bm.edges if len(e.link_faces) == 1])
    bm.free()
    print("shell open boundary edges AFTER rear reshape:", after,
          "(must equal the BEFORE count)")
    replace_wheels(car)
    add_rear_details(car)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT)


main()
