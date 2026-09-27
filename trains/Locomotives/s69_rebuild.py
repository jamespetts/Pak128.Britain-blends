# -*- coding: utf-8 -*-
"""Rebuild the GER S69 4-6-0 locomotive 3D source from ger-claud.blend.

The S69 is not a hand-authored .blend; it is a .dae interchange chain derived from the
GER Claud Hamilton 4-4-0 in
    Git Blends/Pak128.Britain-blends/trains/Locomotives/ger-claud.blend
Each stage below reproduces exactly the transform chain used to produce the shipped
graphics (New/trains/locomotives/ger-s69_*.png). The chain runs in modern Blender
(2.81 or later, which supports `@` matrix multiplication and view_layer.update()).

Prerequisites (run once, Blender 2.79 headless, see stageA_export.py):
    stageA_export.py -- ger-claud.blend <TMP>/claud_loco.dae --layers 1,6
    stageA_export.py -- ger-claud.blend <TMP>/claud_L7.dae   --layers 7
Then run this file in modern Blender (add -- <TMP_DIR> as the final argv):
    blender --background --python s69_rebuild.py -- <TMP_DIR>
It produces <TMP>/s69_s6.dae (final geometry). Import that into a Blender 2.79
working copy (base.blend) and render 8 views, "vehicle alignment", nose at -Y.

The intermediate files land in TMP (a scratch dir); keep s69_s6.dae if you want a
durable source, or save the import as a .blend in the blends repo before rendering.
"""
import os
import sys

import bpy
from mathutils import Vector, Matrix


def _tmp():
    seps = [i for i, a in enumerate(sys.argv) if a == "--"]
    if seps:
        return sys.argv[seps[-1] + 1].rstrip("\\/")
    return os.getcwd()


TMP = _tmp()


def _wipe():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)


def _bbox(o):
    ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
    mn = [min(v[i] for v in ws) for i in range(3)]
    mx = [max(v[i] for v in ws) for i in range(3)]
    return mn, mx


def _import_dae(path):
    _wipe()
    bpy.ops.wm.collada_import(filepath=path)
    return [o for o in bpy.data.objects if o.type == 'MESH']


def _scale_about(o, cy, cz, fy, fz):
    o.matrix_world = (Matrix.Translation(Vector((0, cy, cz)))
                      @ Matrix.Scale(fy, 4, Vector((0, 1, 0)))
                      @ Matrix.Scale(fz, 4, Vector((0, 0, 1)))
                      @ Matrix.Translation(Vector((0, -cy, -cz)))
                      @ o.matrix_world)


def _move_y(o, dy):
    o.matrix_world = Matrix.Translation(Vector((0, dy, 0))) @ o.matrix_world


def _export(path):
    bpy.ops.wm.collada_export(filepath=path, selected=False)


# --- S1: drivers 7ft->6ft6in, third driving axle, splashers, valance --------------
def s1():
    SHRINK = 1.124 / 1.29
    D1_Y, D2_OLD, D2_NEW, D3_Y = 0.8, -0.75, -0.45, -1.70
    meshes = _import_dae(os.path.join(TMP, 'claud_loco.dae'))
    cy = lambda o: (_bbox(o)[0][1] + _bbox(o)[1][1]) / 2.0
    d1 = [o for o in meshes if abs(cy(o) - D1_Y) < 0.08 and len(o.data.polygons) > 1000][0]
    d2 = [o for o in meshes if abs(cy(o) - D2_OLD) < 0.08 and len(o.data.polygons) > 1000][0]
    for o, y in ((d1, D1_Y), (d2, D2_OLD)):
        mn, mx = _bbox(o)
        _scale_about(o, y, (mn[2] + mx[2]) / 2.0, SHRINK, SHRINK)
    _move_y(d2, D2_NEW - D2_OLD)
    d3 = d2.copy()
    d3.data = d2.data.copy()
    bpy.context.scene.collection.objects.link(d3)
    _move_y(d3, D3_Y - D2_NEW)
    for o in list(meshes):
        if o in (d1, d2):
            continue
        mn, mx = _bbox(o)
        cx, ccy = (mn[0] + mx[0]) / 2.0, (mn[1] + mx[1]) / 2.0
        if (0.8 < abs(cx) < 1.0 and 0.3 < mx[1] - mn[1] < 0.6 and mx[2] - mn[2] < 0.3
                and -1.05 < ccy < 0.05):
            _move_y(o, D2_NEW - D2_OLD)
            nd = o.copy()
            nd.data = o.data.copy()
            bpy.context.scene.collection.objects.link(nd)
            _move_y(nd, D3_Y - D2_NEW)
    for o in meshes:
        mn, mx = _bbox(o)
        if (mn[1] < -0.5 and mx[1] > 0.5 and abs(mx[0]) > 0.8
                and mx[2] - mn[2] < 0.3 and len(o.data.polygons) < 60):
            f = (mx[1] - (D3_Y - 0.4)) / (mx[1] - mn[1])
            a = Vector((0, mx[1], 0))
            o.matrix_world = (Matrix.Translation(a)
                              @ Matrix.Scale(f, 4, Vector((0, 1, 0)))
                              @ Matrix.Translation(-a) @ o.matrix_world)
    _export(os.path.join(TMP, 's69_s1.dae'))


# --- S2: lengthen boiler/frame ahead of the cab for the 4-6-0 wheelbase -------------
def s2():
    CUT, SHIFT, EXT = -0.5, -1.23, 1.23
    DRIVERS = (0.8, -0.45, -1.70)
    meshes = _import_dae(os.path.join(TMP, 's69_s1.dae'))
    for o in meshes:
        mn, mx = _bbox(o)
        cx, cyy = (mn[0] + mx[0]) / 2.0, (mn[1] + mx[1]) / 2.0
        if (len(o.data.polygons) > 500 or o.name == 'Cube_009'
                or mn[1] > 0.2
                or (0.6 < abs(cx) and mx[2] - mn[2] < 0.35 and mx[1] > -2.0
                    and mn[1] > -2.0)):
            continue  # drivers, valance, cab zone, splasher furniture: static
        if mx[1] <= CUT:
            _move_y(o, SHIFT)
        elif mn[1] < CUT < mx[1]:
            f = (mx[1] - (mn[1] - EXT)) / (mx[1] - mn[1])
            a = Vector((0, mx[1], 0))
            o.matrix_world = (Matrix.Translation(a)
                              @ Matrix.Scale(f, 4, Vector((0, 1, 0)))
                              @ Matrix.Translation(-a) @ o.matrix_world)
    _export(os.path.join(TMP, 's69_s2.dae'))


# --- S3: Belpaire firebox transplant (L6 wrappers -> L7 Belpaire parts) -------------
def s3():
    SHIFT = 0.30
    REMOVE = ('Cylinder_018', 'Cylinder_019')
    DONOR = ('Cube_005', 'Cylinder_010', 'Cylinder_011', 'Cylinder_025')
    meshes = _import_dae(os.path.join(TMP, 's69_s2.dae'))
    for name in REMOVE:
        o = bpy.data.objects.get(name)
        if o is not None:
            bpy.data.objects.remove(o, do_unlink=True)
    before = {o.name for o in bpy.data.objects}
    bpy.ops.wm.collada_import(filepath=os.path.join(TMP, 'claud_L7.dae'))
    for o in list(bpy.data.objects):
        base = o.name
        for k in DONOR:
            if base == k or base.startswith(k + '.'):
                base = k
                break
        if base in DONOR:
            _move_y(o, SHIFT)
        elif o.name not in before:
            bpy.data.objects.remove(o, do_unlink=True)
    _export(os.path.join(TMP, 's69_s3.dae'))


# --- S4: lengthen the Belpaire firebox (grate 26.5 sq ft vs Claud 21.6) --------------
def s4():
    meshes = _import_dae(os.path.join(TMP, 's69_s3.dae'))
    box = bpy.data.objects['Cube_005']
    mn, mx = _bbox(box)
    f = 1.21 / (mx[1] - mn[1])
    a = Vector((0, mx[1], 0))
    box.matrix_world = (Matrix.Translation(a)
                        @ Matrix.Scale(f, 4, Vector((0, 1, 0)))
                        @ Matrix.Translation(-a) @ box.matrix_world)
    _export(os.path.join(TMP, 's69_s4.dae'))


# --- S5: extend the transplant wrapper to overlap the (shifted) smokebox rear --------
def s5():
    meshes = _import_dae(os.path.join(TMP, 's69_s4.dae'))
    o = bpy.data.objects['Cylinder_025']
    mn, mx = _bbox(o)
    f = (mx[1] + 3.75) / (mx[1] - mn[1])
    a = Vector((0, mx[1], 0))
    o.matrix_world = (Matrix.Translation(a)
                      @ Matrix.Scale(f, 4, Vector((0, 1, 0)))
                      @ Matrix.Translation(-a) @ o.matrix_world)
    _export(os.path.join(TMP, 's69_s5.dae'))


# --- S6: split wrapper faces blue (barrel) / black (saddle), Y threshold -2.7 --------
def s6():
    meshes = _import_dae(os.path.join(TMP, 's69_s5.dae'))
    o = bpy.data.objects['Cylinder_025']
    blue = bpy.data.materials.get('MainColour1')
    if blue is None:
        blue = next(m for m in bpy.data.materials if m.name.startswith('Main'))
    if blue.name not in [m.name if m else None for m in o.data.materials]:
        o.data.materials.append(blue)
    bi = [m.name if m else None for m in o.data.materials].index(blue.name)
    for p in o.data.polygons:
        w = o.matrix_world @ p.center
        if w[1] < -2.7:
            p.material_index = bi
    _export(os.path.join(TMP, 's69_s6.dae'))


if __name__ == '__main__':
    s1()
    s2()
    s3()
    s4()
    s5()
    s6()
    print('S69_REBUILD_DONE -> ' + os.path.join(TMP, 's69_s6.dae'))
