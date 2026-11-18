"""Photo-referenced Typ 86C squareback, rectangular-headlamp facelift.

Geometry landmarks estimated directly from polo-b.jpg and polo-d.jpg.
Dimensions supplied in the geometry brief calibrate the photographic proportions.
Run build() in the live Blender 4.5 editor; no file opens or saves.
"""
import bpy
import importlib.util
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("polo_mesh_helpers", ROOT / "peugeot_205_build.py")
helpers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helpers)
helpers.P = "VWPoloMk2"
material, mesh, box = helpers.material, helpers.mesh, helpers.box
panel, join, loft, wheel = helpers.panel, helpers.join, helpers.loft, helpers.wheel


def build():
    bpy.ops.object.select_all(action=next(
        e.identifier for e in bpy.ops.object.select_all.get_rna_type().properties["action"].enum_items
        if e.identifier == "SELECT"))
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint", (.86, .86, .82))
    black = material("Plastic", (.025, .031, .037))
    rubber = material("Rubber", (.018, .021, .024))
    glass = material("Glass", (.065, .14, .20), .32)
    silver = material("Silver", (.56, .59, .61))
    lamp = material("Headlamp", (.88, .89, .79))
    amber = material("Amber", (.90, .31, .025))
    red = material("TailRed", (.62, .022, .018))
    white = material("PlateWhite", (.90, .91, .85))
    yellow = material("PlateYellow", (.94, .65, .035))
    # Photo b: low, nearly flat bonnet, straight shoulder, tall squareback.
    stations = [(-1.775, .718, .790), (-1.63, .765, .815),
                (-1.1675, .785, .838), (-.64, .775, .870),
                (.49, .785, .870), (1.1675, .770, .870),
                (1.695, .735, .855), (1.775, .710, .800)]
    rings = []
    for y, w, z in stations:
        rings.append([(-w*.92, y, .210), (w*.92, y, .210),
                      (w, y, .48), (w, y, z-.035), (w*.96, y, z),
                      (-w*.96, y, z), (-w, y, z-.035), (-w, y, .48)])
    lower = loft("LowerBody", rings, paint)
    # Photo d: windscreen rises about 0.45 m over 0.48 m longitudinally.
    # Sides are planar so every glass panel has an exact support plane.
    section = [(-.64, .870), (-.16, 1.320), (-.06, 1.350),
               (1.24, 1.350), (1.36, 1.310), (1.735, .870)]
    def side_x(z):
        return .744 - .21*(z-.870)
    verts = [(s*side_x(z), y, z) for s in [-1, 1] for y, z in section]
    n = len(section)
    faces = [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]
    faces += [(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)]
    cabin = mesh("Cabin", verts, faces, paint)
    body = lower
    for y in [-1.1675, 1.1675]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.299, depth=1.95,
                                           location=(0, y, .28),
                                           rotation=(0, math.pi/2, 0))
        cutter = bpy.context.object
        bpy.context.view_layer.objects.active = body
        mod = body.modifiers.new("WheelOpening", "BOOLEAN")
        mod.operation = next(e.identifier for e in mod.bl_rna.properties["operation"].enum_items
                             if e.identifier == "DIFFERENCE")
        mod.object = cutter
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter, do_unlink=True)
    assert len(body.data.polygons), "Wheel-opening boolean removed the lower body"
    body = join("Body", [body, cabin])
    wheels = [wheel("Wheel"+side+str(i), s*.687, y, rubber, silver)
              for side, s in [("L", -1), ("R", 1)]
              for i, y in enumerate([-1.1675, 1.1675])]
    trim = [box("FrontBumper", (0, -1.7575, .44), (1.51, .13, .20), black),
            box("RearBumper", (0, 1.7625, .44), (1.47, .13, .18), black)]
    for s in [-1, 1]:
        trim.append(box("SideStrip", (s*.777, .20, .475), (.012, 2.19, .033), black))
        trim.append(box("DoorHandle", (s*.779, .41, .808), (.012, .145, .030), black))
        # Small door shut line and one long rear quarter panel, not five doors.
        trim.append(box("DoorShut", (s*.782, .55, .665), (.005, .008, .31), black))
    join("Bumpers", trim)
    heads = []
    for s in [-1, 1]:
        heads.append(box("Headlamp", (s*.522, -1.782, .695), (.278, .020, .170), lamp))
        heads.append(box("Indicator", (s*.697, -1.777, .695), (.065, .022, .170), amber))
    join("Headlamps", heads)
    tails = []
    for s in [-1, 1]:
        tails.append(box("TailLamp", (s*.570, 1.779, .695), (.230, .020, .190), red))
        tails.append(box("TailIndicator", (s*.570, 1.791, .750), (.230, .005, .055), amber))
        tails.append(box("TailReverse", (s*.524, 1.792, .686), (.085, .005, .039), white))
    join("Taillamps", tails)
    grille = [box("GrilleBase", (0, -1.789, .695), (.755, .018, .170), black)]
    for z in [.642, .683, .724, .765]:
        grille.append(box("GrilleSlat", (0, -1.801, z), (.745, .006, .008), silver))
    # Raised VW roundel: circular perimeter and separate V/W strokes.
    radius = .060
    vv = [(r*math.sin(i*math.tau/24), -1.814, .700+r*math.cos(i*math.tau/24))
          for r in [radius, radius-.008] for i in range(24)]
    grille.append(mesh("BadgeRing", vv,
                       [(i, (i+1)%24, (i+1)%24+24, i+24) for i in range(24)], silver))
    def stroke(a, b):
        dx, dz = b[0]-a[0], b[1]-a[1]
        le = math.hypot(dx, dz)
        ox, oz = -.004*dz/le, .004*dx/le
        return mesh("BadgeStroke", [(a[0]+ox,-1.815,a[1]+oz),
                                    (a[0]-ox,-1.815,a[1]-oz),
                                    (b[0]-ox,-1.815,b[1]-oz),
                                    (b[0]+ox,-1.815,b[1]+oz)], [(0,1,2,3)], silver)
    for a,b in [((-.030,.737),(0,.702)),((0,.702),(.030,.737)),
                ((-.038,.706),(-.021,.665)),((-.021,.665),(0,.691)),
                ((0,.691),(.021,.665)),((.021,.665),(.038,.706))]:
        grille.append(stroke(a,b))
    join("Grille", grille)
    join("Plates", [box("FrontPlate", (0, -1.826, .43), (.38, .003, .105), white),
                    box("RearPlate", (0, 1.798, .685), (.38, .008, .105), yellow)])
    join("Mirrors", [box("Mirror", (s*.747, -.515, .948), (.076, .128, .088), black)
                      for s in [-1, 1]])
    # Glazing LAST: six disconnected closed panels, precisely 15 mm outside
    # their supporting body planes, plus 3 mm outward thickness.
    windows = []
    def wind_y(z):
        return -.64 + (z-.870)*.48/.45
    windows.append(panel("Windscreen",
                         [(-.680,wind_y(.913),.913),(.680,wind_y(.913),.913),
                          (.605,wind_y(1.285),1.285),(-.605,wind_y(1.285),1.285)],
                         glass, (0,-.45,.48)))
    def side_points(s, yz):
        return [(s*side_x(z), y, z) for y,z in yz]
    for s in [-1, 1]:
        windows.append(panel("DoorGlass", side_points(s,
                         [(-.545,.912),(.493,.912),(.480,1.300),(-.137,1.300)]),
                         glass, (s,0,.21)))
        windows.append(panel("QuarterGlass", side_points(s,
                         [(.604,.912),(1.630,.912),(1.324,1.279),
                          (1.239,1.306),(.604,1.306)]),
                         glass, (s,0,.21)))
    def rear_y(z):
        return 1.735 - (z-.870)*.375/.44
    windows.append(panel("HatchGlass",
                         [(-.662,rear_y(.929),.929),(.662,rear_y(.929),.929),
                          (.600,rear_y(1.266),1.266),(-.600,rear_y(1.266),1.266)],
                         glass, (0,.44,.375)))
    glazing = join("Glazing", windows)
    glazing["panel_gap_metres"] = .015
    glazing["panel_count"] = 6
    scene = bpy.context.scene
    scene.unit_settings.scale_length = 1
    bpy.context.view_layer.update()
    objs = [o for o in scene.objects if o.type == "MESH"]
    points = [o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
    print("VW_POLO_MK2", len(objs), "bbox",
          [round(max(p[i] for p in points)-min(p[i] for p in points),6) for i in range(3)])
    return objs
