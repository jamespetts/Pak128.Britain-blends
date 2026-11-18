# Explicit-ring rebuild of the Ford Anglia 105E body (Hull + Cabin) - run via Blender MCP.
# Stations from reference photographs (ai/temp/anglia-refs/):
#   y -1.95..1.95 (L 3.91), axles -1.23 / +1.07 (WB 2.299), roof z 1.436,
#   bonnet z 0.925 at cowl, BOOT LID ~bonnet level (z 1.05 front -> 0.98 rear),
#   rear window base z 1.15 (a short step above the boot lid), window top at
#   roof rear edge y +1.28 -> base y +1.345 (near-vertical, the defining shape),
#   tail panel y 1.868 down to z 0.30, tail lamps x +-0.45 z 0.74..0.94 (existing objects).
import bpy

PAINT = (0.72, 0.74, 0.76, 1.0)
GLASS = (0.06, 0.08, 0.10, 1.0)

def get_mat(name, rgba):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = rgba
    m.diffuse_color = rgba
    return m

def kill(name):
    o = bpy.data.objects.get(name)
    if o:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)

def build_mesh(name, verts, faces, face_mats, mats):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    for f, mi in zip(me.polygons, face_mats):
        f.material_index = mi
    return ob

paint = get_mat('AngliaPaint', PAINT)
glass = get_mat('AngliaGlass', GLASS)
kill('FordAnglia105E_Hull')
kill('FordAnglia105E_Cabin')

# ---------------- HULL ----------------
# (y, half-width, z-bottom, z-top): boot lid near bonnet level, sloping gently down.
hull_rings = [
    (-1.950, 0.520, 0.420, 0.800),
    (-1.870, 0.640, 0.360, 0.855),
    (-1.600, 0.710, 0.300, 0.900),
    (-1.230, 0.725, 0.280, 0.920),
    (-0.940, 0.725, 0.280, 0.925),
    ( 0.000, 0.725, 0.280, 0.955),
    ( 1.070, 0.720, 0.280, 1.000),
    ( 1.380, 0.705, 0.280, 1.050),
    ( 1.720, 0.665, 0.290, 1.010),
    ( 1.800, 0.640, 0.300, 0.980),
    ( 1.868, 0.615, 0.320, 0.950),
]
def ring(hw, zb, zt):
    c = 0.86 * hw
    return [(-c, zt), (c, zt), (hw, zt - 0.11), (hw, zb + 0.10),
            (c, zb), (-c, zb), (-hw, zb + 0.10), (-hw, zt - 0.11)]

verts = []
rings = []
for (y, hw, zb, zt) in hull_rings:
    ids = []
    for (x, z) in ring(hw, zb, zt):
        ids.append(len(verts))
        verts.append((x, y, z))
    rings.append(ids)
faces = []
fm = []
n = 8
for a, b in zip(rings[:-1], rings[1:]):
    for i in range(n):
        faces.append((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        fm.append(0)
faces.append(tuple(reversed(rings[0]))); fm.append(0)
faces.append(tuple(rings[-1])); fm.append(0)
build_mesh('FordAnglia105E_Hull', verts, faces, fm, [paint])

# ---------------- CABIN ----------------
c = []
def V(p):
    c.append(p); return len(c) - 1
# windscreen
ws_b_l = V((-0.630, -0.940, 0.925)); ws_b_r = V((0.630, -0.940, 0.925))
ws_t_l = V((-0.580, -0.570, 1.436)); ws_t_r = V((0.580, -0.570, 1.436))
# roof
rf_r_l = V((-0.580, 1.280, 1.436)); rf_r_r = V((0.580, 1.280, 1.436))
# backlight (two segments, slight crown)
bl_m_l = V((-0.555, 1.312, 1.300)); bl_m_r = V((0.555, 1.312, 1.300))
bl_b_l = V((-0.520, 1.345, 1.150)); bl_b_r = V((0.520, 1.345, 1.150))
# belt lines (cabin bottom edges sitting on the hull)
bt_fr_l = V((-0.660, -0.940, 0.925)); bt_fr_r = V((0.660, -0.940, 0.925))
bt_rf_l = V((-0.620, 1.345, 1.050)); bt_rf_r = V((0.620, 1.345, 1.050))
# B-pillar stations (thin painted strips over the glass)
bp1_l = V((-0.665, 0.290, 0.945)); bp1_r = V((0.665, 0.290, 0.945))
bp1_tl = V((-0.585, 0.290, 1.436)); bp1_tr = V((0.585, 0.290, 1.436))
bp2_l = V((-0.665, 0.340, 0.945)); bp2_r = V((0.665, 0.340, 0.945))
bp2_tl = V((-0.585, 0.340, 1.436)); bp2_tr = V((0.585, 0.340, 1.436))

cf = []
cm = []
# windscreen (glass)
cf.append((ws_b_l, ws_b_r, ws_t_r, ws_t_l)); cm.append(1)
# roof (paint)
cf.append((ws_t_l, ws_t_r, rf_r_r, rf_r_l)); cm.append(0)
# backlight (glass)
cf.append((rf_r_l, rf_r_r, bl_m_r, bl_m_l)); cm.append(1)
cf.append((bl_m_l, bl_m_r, bl_b_r, bl_b_l)); cm.append(1)
# sides (glass panes)
cf.append((bt_fr_l, bt_rf_l, rf_r_l, ws_t_l)); cm.append(1)
cf.append((bt_rf_r, bt_fr_r, ws_t_r, rf_r_r)); cm.append(1)
# B-pillar strips (paint), slightly proud of the glass
cf.append((bp1_l, bp2_l, bp2_tl, bp1_tl)); cm.append(0)
cf.append((bp2_r, bp1_r, bp1_tr, bp2_tr)); cm.append(0)
build_mesh('FordAnglia105E_Cabin', c, cf, cm, [paint, glass])

out = r"C:\Users\James E. Petts\Documents\Development\Simutrans\PakBritain sources\Git Blends\Pak128.Britain-blends\citycars\4.5\ford-anglia-105e.blend"
bpy.ops.wm.save_as_mainfile(filepath=out)
print('EXPLICIT_BUILD_OK')
