"""T72 1989-90 UK Premium facelift saloon, derived from saved T12 master.

Reference 4 governs the split grille, lamps and bumper treatment.
References 1/2 show earlier saloon noses; reference 3 is a hatchback, not
evidence for a saloon rear-window or boot alteration. Saloon rear structure
is inherited; revised rear lamp subdivision is provisional for user review.
Calibration inherited: 4.400 x 1.690 x 1.395 m; wheelbase 2.550 m.
No production paint selection: inherited neutral inspection material only.
"""
import bpy
import os
import json
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'NissanBluebirdT72'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'nissan-bluebird-t72.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'nissan-bluebird-t72')


def configure():
    h.P, h.MASTER, h.REF = P, MASTER, REF


def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)


def inherit():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(
        ROOT, 'citycars', '4.5', 'nissan-bluebird-t12.blend'))
    for collection in [bpy.data.objects, bpy.data.meshes, bpy.data.materials,
                       bpy.data.scenes, bpy.data.cameras]:
        for item in collection:
            if 'NissanBluebirdT12' in item.name:
                item.name = item.name.replace('NissanBluebirdT12', P)
    configure()
    save()


def facelift():
    configure()
    remove = ['Grille', 'GrilleBar_', 'Headlamp_', 'FrontCornerLamp_',
              'BumperChrome_', 'Taillamp_', 'ReverseLamp_', 'RearIndicator_']
    for ob in list(bpy.context.scene.objects):
        suffix = ob.name.removeprefix(P+'_')
        if any(suffix == s or suffix.startswith(s) for s in remove):
            bpy.data.objects.remove(ob, do_unlink=True)
    paint, dark, chrome, lamp, red, amber = [
        bpy.data.materials[P+n] for n in
        ['Paint', 'Rubber', 'Chrome', 'Lamp', 'Tail', 'Amber']]
    # Image 4: two dark horizontal openings, narrow central painted bridge.
    for tag, sg in [('L', 1), ('R', -1)]:
        h.box('Grille_'+tag, (sg*.177, -2.176, .748),
              (.320, .027, .126), dark)
        for i, z in enumerate([.712, .755, .795]):
            h.box('GrilleSlat_'+tag+str(i), (sg*.177, -2.193, z),
                  (.306, .009, .009), chrome if i == 2 else dark)
        h.box('Headlamp_'+tag, (sg*.552, -2.166, .746),
              (.407, .035, .147), lamp)
        h.box('FrontCornerLamp_'+tag, (sg*.771, -2.162, .746),
              (.055, .030, .143), lamp)
        # Saloon housing retained within flat rear cap, never crossing corner.
        h.box('Taillamp_'+tag, (sg*.535, 2.174, .800),
              (.460, .026, .180), red)
        h.box('RearIndicator_'+tag, (sg*.535, 2.190, .850),
              (.440, .018, .065), amber)
        h.box('ReverseLamp_'+tag, (sg*.410, 2.190, .798),
              (.190, .020, .035), lamp)
    h.box('GrilleBridge', (0, -2.184, .750), (.030, .025, .135), paint)
    h.box('NissanBadge', (0, -2.195, .775), (.032, .010, .027), chrome)
    # Later car's dark bumper lacks the early bright bumper-top strip.
    # No spoiler, auxiliary lamps or extra body blocks.
    glass = bpy.data.materials[P+'Glass']
    glass.diffuse_color = (0, 0, 0, 1)
    for node in glass.node_tree.nodes:
        if node.type == 'BSDF_PRINCIPLED':
            node.inputs['Base Color'].default_value = (0, 0, 0, 1)
    save()


def export():
    configure()
    h.export()


def capture(stem, direction, scale=5.1, perspective=False):
    configure()
    h.capture(stem, direction, scale, perspective)


def bounds():
    rows = [{'name': o.name, 'world_bounds_metres': cb.world_bbox(o)}
            for o in bpy.context.scene.objects if o.type == 'MESH']
    with open(os.path.join(REF, 'bounds-metres.json'), 'w') as f:
        json.dump(rows, f, indent=2)
    return rows
