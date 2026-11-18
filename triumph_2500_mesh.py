"""Triumph 2500 Stage A variant; inherits the saved 2000 Mk2 shell unchanged.

Local references 1-3 show 2500 S badges; reference 4 shows 2500 INJECTION.
This master uses the early injection-style fine grille, not the S wheels.
All four references are front three-quarters: no rear/profile verification.
Paint is the inherited neutral placeholder, not a selected colourway.
"""
import os
import bpy
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'Triumph2500'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'triumph-2500.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'triumph-2500')
SOURCE = os.path.join(ROOT, 'citycars', '4.5', 'triumph-2000-mk2.blend')


def configure():
    h.P, h.MASTER, h.REF = P, MASTER, REF


def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)


def badge_text(stem, text, location, size, rear=False):
    curve = bpy.data.curves.new(P+'_'+stem, 'FONT')
    curve.body = text
    curve.size = size
    curve.align_x = 'CENTER'
    curve.extrude = .0005
    ob = bpy.data.objects.new(P+'_'+stem, curve)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = location
    # Text local +Z faces outwards from front/rear vertical panels.
    import math
    ob.rotation_euler = (math.pi/2, 0, math.pi if rear else 0)
    curve.materials.append(bpy.data.materials[P+'Chrome'])
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    vals = [i.identifier for i in bpy.ops.object.convert.get_rna_type().properties['target'].enum_items]
    bpy.ops.object.convert(target=next(v for v in vals if v == 'MESH'))
    return bpy.context.view_layer.objects.active


def build():
    bpy.ops.wm.open_mainfile(filepath=SOURCE)
    old = 'Triumph2000Mk2'
    for collection in [bpy.data.objects, bpy.data.meshes, bpy.data.materials,
                       bpy.data.cameras, bpy.data.scenes, bpy.data.worlds]:
        for block in collection:
            if block.name.startswith(old):
                block.name = P+block.name[len(old):]
    configure()
    save()
    chrome = bpy.data.materials[P+'Chrome']
    dark = bpy.data.materials[P+'Grille']
    # Reference 4: larger rectangular black injection badge, fine bright rim.
    old_badge = bpy.data.objects[P+'_GrilleBadge']
    points = [old_badge.matrix_world @ v.co for v in old_badge.data.vertices]
    y = min(p.y for p in points)
    bpy.data.objects.remove(old_badge, do_unlink=True)
    h.box('GrilleBadgeRim', (0,y+.005,.730), (.165,.020,.094), chrome)
    h.box('GrilleBadge', (0,y-.006,.730), (.150,.010,.079), dark)
    badge_text('Badge2500', '2500', (0,y-.013,.735), .040)
    badge_text('BadgeInjection', 'INJECTION', (0,y-.013,.708), .015)
    # Boot badge support is inherited tail panel; placement not rear-photo verified.
    hull = bpy.data.objects[P+'_Hull']
    tail_y = max((hull.matrix_world @ v.co).y for v in hull.data.vertices)
    h.box('BootBadgeArea', (.43,tail_y+.013,.858), (.27,.027,.047), dark)
    badge_text('BootBadge2500', '2500', (.43,tail_y+.028,.843), .038, rear=True)
    glass = bpy.data.materials[P+'Glass']
    glass.diffuse_color = (0,0,0,1)
    if glass.use_nodes:
        node = next(n for n in glass.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        node.inputs['Base Color'].default_value = (0,0,0,1)
    bpy.context.scene['variant_source'] = SOURCE
    bpy.context.scene['reference_limitation'] = 'Four front three-quarter photographs only; inherited shell; rear badge placement unverified.'
    save()


def export():
    configure()
    window = bpy.context.window_manager.windows[0]
    with bpy.context.temp_override(window=window, screen=window.screen,
                                   scene=window.scene, view_layer=window.view_layer):
        h.export()


def capture(stem, direction, scale=5.5, perspective=True):
    configure()
    h.capture(stem, direction, scale, perspective)


def bounds(path):
    configure()
    h.bounds(path)
