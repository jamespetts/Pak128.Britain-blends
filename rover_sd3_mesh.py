"""Photograph-referenced Rover SD3 Stage A mesh, front -Y, units metres.

Shape references: citycars/references/rover-200-sd3/sd3-[1-4].jpg.
The first two govern the pre-1987 lamps; later images corroborate the shell.
Run build() through the live Blender 4.5 MCP. No other scene is changed.
"""
import bpy
import bmesh
import importlib.util
import json
import math
import os
from mathutils import Vector

ROOT = os.path.dirname(os.path.abspath(__file__))
PREFIX = 'Rover200SD3'
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'rover-200-sd3.blend')


def builder():
    spec = importlib.util.spec_from_file_location('sd3_car_builder', os.path.join(ROOT, 'car_builder.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build():
    cb = builder()
    s = cb.SPECS['rover_200_sd3']
    old = bpy.data.scenes.get('Rover200SD3 Stage A')
    if old:
        for ob in list(old.objects):
            if ob.name.startswith(PREFIX):
                bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.scenes.remove(old)
    sc = bpy.data.scenes.new('Rover200SD3 Stage A')
    bpy.context.window.scene = sc
    # Enum identifiers are obtained from this Blender's RNA.
    systems = sc.unit_settings.bl_rna.properties['system'].enum_items
    sc.unit_settings.system = next(i.identifier for i in systems if i.identifier == 'METRIC')
    sc.unit_settings.scale_length = 1.0
    colours = {
        'Paint': (.48, .06, .07, 1), 'Glass': (0, 0, 0, 1),
        'Tyre': (.012, .012, .012, 1), 'Hub': (.55, .55, .57, 1),
        'Lamp': (.88, .88, .80, 1), 'Tail': (.65, .015, .02, 1),
        'Amber': (.95, .30, .015, 1), 'Bumper': (.025, .025, .027, 1),
        'Chrome': (.60, .59, .53, 1), 'Plate': (.88, .88, .84, 1),
    }
    m = {k: cb.material(PREFIX + k, v) for k, v in colours.items()}

    def boxes(tag, items, mat):
        return cb.add_boxes(PREFIX + '_' + tag, [(a, 0) for a in items], [m[mat]])

    def panel(tag, points, normal, mat='Glass', proud=.014):
        n = Vector(normal).normalized()
        base = [Vector(p) for p in points]
        vs = [tuple(p + n * d) for d in (-.003, proud) for p in base]
        count = len(base)
        fs = [tuple(range(count - 1, -1, -1)), tuple(range(count, count * 2))]
        fs += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
               for i in range(count)]
        return cb.add_mesh(PREFIX + '_' + tag, vs, fs, [m[mat]], [0] * len(fs))

    hull = cb.build_hull(s, [m['Paint'], m['Bumper']], PREFIX)
    # Closed arches expose the upper tyre profile instead of burying the wheels.
    # The cutters exist only in the new scene and are removed immediately.
    for cy in (cb._fa(s), cb._ra(s)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.305, depth=2.0,
                                            location=(0, cy, .280),
                                            rotation=(0, math.pi / 2, 0))
        cutter = bpy.context.object
        mod = hull.modifiers.new('SD3 wheel arch', 'BOOLEAN')
        mod.operation = next(i.identifier for i in mod.bl_rna.properties['operation'].enum_items
                             if i.identifier == 'DIFFERENCE')
        mod.object = cutter
        bpy.context.view_layer.objects.active = hull
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter, do_unlink=True)

    for tag, cy, sign in [('FL', cb._fa(s), 1), ('FR', cb._fa(s), -1),
                           ('RL', cb._ra(s), 1), ('RR', cb._ra(s), -1)]:
        cb.build_wheel(PREFIX + '_Wheel_' + tag, sign * (s['W'] / 2 - .045),
                       cy, .280, .280, .165, [m['Tyre'], m['Hub']])

    # A new, four-door notchback cabin. Roof ends well ahead of the boot.
    stations = [(-.940, .915, .750), (-.430, 1.366, .664),
                (.650, 1.366, .664), (1.160, .975, .750)]
    verts = []
    for y, z, hw in stations:
        zb = cb._deck_z(s, y) - .010
        verts += [(-.750, y, zb), (.750, y, zb),
                  (hw, y, z), (0, y, z + (.012 if -.43 <= y <= .65 else 0)),
                  (-hw, y, z)]
    faces = [(4, 3, 2, 1, 0)]
    for j in range(3):
        for i in range(5):
            faces.append((j*5+i, j*5+(i+1)%5, (j+1)*5+(i+1)%5, (j+1)*5+i))
    faces.append(tuple(range(15, 20)))
    cb.add_mesh(PREFIX + '_Cabin', verts, faces, [m['Paint']], [0]*len(faces))

    # Screens follow both roof crown segments and are proud along the face normal.
    def screen(tag, y0, z0, y1, z1, reverse=False):
        dy, dz = y1-y0, z1-z0
        # Interpolate the cabin support including the changing half-width.
        points = []
        for t, fractions in [(.065, [-.94, 0, .94]), (.935, [.94, 0, -.94])]:
            y, z = y0+dy*t, z0+dz*t
            hw = .750 + (.664-.750)*t
            if reverse:
                hw = .664 + (.750-.664)*t
            for x in fractions:
                crown = .012 * (t if not reverse else 1-t) * (1-abs(x))
                points.append((hw*x, y, z+crown))
        normal = (0, -dz, dy)
        if reverse:
            normal = (0, -dz, dy)
        panel(tag, points, normal)
    screen('Windscreen', -.940, .915, -.430, 1.366)
    screen('RearScreen', .650, 1.366, 1.160, .975, True)

    def side_x(y, z):
        zb = cb._deck_z(s, y) - .010
        return .750 + (.664-.750) * (z-zb) / (1.366-zb)
    windows = [
        ('FrontDoorGlass', [(-.865, .955), (-.397, 1.329), (.075, 1.329), (.075, .965)]),
        ('RearDoorGlass', [(.145, .968), (.145, 1.329), (.605, 1.329), (.790, 1.180), (.700, .975)]),
        ('QuarterGlass', [(.752, .979), (.832, 1.153), (1.067, .979)]),
    ]
    for sign, side in [(1, 'L'), (-1, 'R')]:
        for tag, yz in windows:
            pts = [(sign*side_x(y, z), y, z) for y, z in yz]
            panel(tag+'_'+side, pts, (sign, 0, .20))
        # Door shut-lines and four handles make the saloon's door arrangement explicit.
        for num, y in [(1, .105), (2, .850)]:
            boxes('DoorSeam%d_%s' % (num, side),
                  [(sign*.789, y, .620, .008, .010, .590)], 'Bumper')
        for num, y in [(1, -.050), (2, .640)]:
            boxes('Handle%d_%s' % (num, side),
                  [(sign*.789, y, .875, .025, .125, .033)], 'Bumper')
        boxes('Mirror_'+side, [(sign*.820, -.790, .991, .170, .190, .110)], 'Bumper')
        boxes('RubbingStrip_'+side, [(sign*.800, .050, .564, .025, 2.350, .039)], 'Bumper')
        boxes('RubbingInsert_'+side, [(sign*.814, .050, .565, .009, 2.350, .010)], 'Chrome')

    # Broad rectangular frontal lamps with actual corner returns.
    for sign, side in [(1, 'L'), (-1, 'R')]:
        boxes('Headlamp_'+side, [(sign*.537, -2.073, .741, .390, .042, .148)], 'Lamp')
        panel('HeadlampReturn_'+side,
              [(sign*.735, -2.080, .667), (sign*.735, -2.080, .815),
               (sign*.782, -1.870, .833), (sign*.782, -1.870, .678)],
              (sign, -.25, 0), 'Lamp', .009)
    boxes('Grille', [(0, -2.079, .735, .660, .040, .128)], 'Bumper')
    boxes('GrilleBars', [(0, -2.102, z, .640, .010, .008) for z in (.700, .740, .780)], 'Chrome')
    boxes('Badge', [(0, -2.111, .739, .047, .014, .068)], 'Chrome')
    for end, yc in [('F', -2.032), ('R', 2.032)]:
        boxes('Bumper_'+end, [(0, yc, .490, 1.575, .136, .205)], 'Bumper')
        boxes('BumperInsert_'+end, [(0, yc+(-.071 if end=='F' else .071),
                                     .545, 1.557, .014, .015)], 'Chrome')
        for sign, side in [(1, 'L'), (-1, 'R')]:
            boxes('BumperReturn_'+end+'_'+side,
                  [(sign*.780, yc+(.120 if end=='F' else -.120),
                    .490, .050, .360, .205)], 'Bumper')
    boxes('Plate_F', [(0, -2.110, .463, .360, .020, .095)], 'Plate')
    boxes('RearPlateSurround', [(0, 2.054, .716, .760, .040, .292)], 'Bumper')
    boxes('Plate_R', [(0, 2.079, .714, .390, .020, .125)], 'Plate')
    # Pre-1987 tall clusters: amber across the top, two red rows below.
    for sign, side in [(1, 'L'), (-1, 'R')]:
        boxes('Taillamp_'+side, [(sign*.579, 2.054, .713, .360, .044, .262)], 'Tail')
        boxes('RearIndicator_'+side, [(sign*.579, 2.080, .805, .360, .018, .078)], 'Amber')
        # Project the wraparound panels onto the local, slightly tapered body side.
        for tag, za, zb, mat in [('TailReturn', .584, .764, 'Tail'),
                                  ('IndicatorReturn', .764, .846, 'Amber')]:
            pts = []
            for y, z in [(1.805, za), (1.805, zb), (2.035, zb), (2.035, za)]:
                hwmax = s['W']/2*cb._taper(s, y)
                z0, z1 = cb._under_z(s, y), cb._deck_z(s, y)
                zl = z0+.22*(z1-z0)
                x = hwmax*(1-.035*(z-zl)/(z1-zl))
                pts.append((sign*x, y, z))
            panel(tag+'_'+side, pts, (sign, .08, .035), mat, .009)
        boxes('TailDivider_'+side, [(sign*.579, 2.084, .674, .360, .014, .009)], 'Chrome')

    finish(sc)
    sc.world = bpy.data.worlds.new(PREFIX+'ReviewWorld')
    sc.world.color = (.32, .32, .32)
    # Save only the new scene and its dependencies; leave the loaded Metro scene intact.
    os.makedirs(os.path.dirname(MASTER), exist_ok=True)
    bpy.data.libraries.write(MASTER, {sc}, fake_user=True)
    colours_path = os.path.join(ROOT, 'citycars', 'rover-200-sd3-colours.json')
    with open(colours_path, 'w') as f:
        json.dump([['TargaRed', [.48,.06,.07]], ['SilverLeaf', [.55,.56,.57]],
                   ['ZirconBlue', [.06,.10,.26]], ['ArumWhite', [.85,.85,.82]]], f, indent=2)
    print('SAVED', MASTER, 'scene meshes', sum(o.type == 'MESH' for o in sc.objects))
    return sc


def finish(sc):
    """Include the protruding lamps, plates and bumpers in the published length."""
    cb = builder()
    bars = sc.objects[PREFIX+'_GrilleBars']
    dark = cb.material(PREFIX+'GrilleSlats', (.055, .055, .055, 1))
    bars.data.materials.clear()
    bars.data.materials.append(dark)
    if not sc.get('sd3_overall_length_fitted'):
        for ob in sc.objects:
            if ob.type != 'MESH':
                continue
            for v in ob.data.vertices:
                y = v.co.y
                if y < -1.700:
                    v.co.y = -1.700 + (y+1.700)*(.378/.420)
                elif y > 1.700:
                    v.co.y = 1.700 + (y-1.700)*(.378/.410)
        sc['sd3_overall_length_fitted'] = True


def review():
    """Diagnostic images only, not pakset sprite renders."""
    sc = bpy.context.scene
    cam = sc.objects.get(PREFIX + '_ReviewCamera')
    if cam is None:
        cam = bpy.data.objects.new(PREFIX + '_ReviewCamera',
                                  bpy.data.cameras.new(PREFIX + '_ReviewCamera'))
        sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = next(i.identifier for i in cam.data.bl_rna.properties['type'].enum_items
                         if i.identifier == 'PERSP')
    cam.data.lens = 60
    try:
        sc.render.engine = 'BLENDER_WORKBENCH'
    except TypeError as error:
        raise RuntimeError(str(error))
    shading = sc.display.shading
    shading.color_type = next(i.identifier for i in shading.bl_rna.properties['color_type'].enum_items
                              if i.identifier == 'MATERIAL')
    shading.light = next(i.identifier for i in shading.bl_rna.properties['light'].enum_items
                         if i.identifier == 'STUDIO')
    shading.show_shadows = True
    shading.show_cavity = True
    sc.render.resolution_x = 960
    sc.render.resolution_y = 700
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = next(
        i.identifier for i in sc.render.image_settings.bl_rna.properties['file_format'].enum_items
        if i.identifier == 'PNG')
    folder = os.path.join(ROOT, 'citycars', 'references', 'rover-200-sd3')
    target = Vector((0, 0, .690))
    angles = [(.58, -1, .32), (1, 1, .36), (.68, -1, .46), (.85, 1, .35)]
    for index, direction in enumerate(angles, 1):
        cam.location = target + Vector(direction).normalized() * 8.5
        cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(folder, 'model-sd3-%d-final.png' % index)
        bpy.ops.render.render(write_still=True)
    for index in range(8):
        theta = math.radians(index*45)
        cam.location = target + Vector((math.sin(theta), -math.cos(theta), .38)).normalized()*8.5
        cam.rotation_euler = (target-cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(folder, 'turn-%d.png' % index)
        bpy.ops.render.render(write_still=True)
    print('REVIEW_CAPTURES', folder)
