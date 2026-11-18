"""Fixed photo-referenced Renault Clio I five-door geometry, Blender 4.5."""
import bpy
import math
import importlib.util
import os
import sys
from mathutils import Vector

# Reuse the fixed mesh primitives; importing does not build the Peugeot.
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location(
    "clio_primitives", os.path.join(os.path.dirname(__file__), "peugeot_205_build.py"))
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
h.P = "RenaultClioI"


def build():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint = h.material("Paint", (.86, .86, .82))
    black = h.material("Plastic", (.032, .038, .044))
    rubber = h.material("Rubber", (.021, .024, .027))
    glass = h.material("Glass", (.065, .135, .19), .25)
    silver = h.material("Silver", (.55, .57, .57))
    head = h.material("Headlamp", (.84, .86, .79))
    red = h.material("TailRed", (.58, .026, .027))
    amber = h.material("Amber", (.77, .25, .025))
    white = h.material("PlateWhite", (.88, .88, .82))
    yellow = h.material("PlateYellow", (.92, .62, .035))
    # clio-a/c image landmarks: bonnet ~25% of length, long cabin,
    # almost level crowned roof, inclined short hatch, round wheel apertures.
    stations = [(-1.80, .665, .765), (-1.70, .758, .809),
                (-1.27, .800, .861), (-.92, .808, .895),
                (-.30, .808, .906), (.54, .804, .910),
                (1.22, .789, .913), (1.67, .753, .875),
                (1.79, .692, .797)]
    rings = []
    for y, w, z in stations:
        rings.append([(-w*.91, y, .215), (w*.91, y, .215),
                      (w*.985, y, .39), (w, y, .64),
                      (w*.991, y, z-.075), (w*.945, y, z-.012),
                      (w*.78, y, z), (-w*.78, y, z),
                      (-w*.945, y, z-.012), (-w*.991, y, z-.075),
                      (-w, y, .64), (-w*.985, y, .39)])
    lower = h.loft("LowerBody", rings, paint)
    # Cabin sides are explicit supporting planes for the exterior glazing.
    # Roof shoulders round into a slight transverse crown.
    profile = [(-.945, .88), (-.392, 1.313), (-.245, 1.36),
               (.88, 1.36), (1.07, 1.313), (1.73, .88)]
    def side_x(z):
        return .772 - .255*(z-.88)
    n = len(profile)
    vertices = [(s*side_x(z), y, z) for s in [-1, 1] for y, z in profile]
    faces = [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]
    faces += [(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)]
    cabin = h.mesh("Cabin", vertices, faces, paint)
    crown = h.loft("RoofCrown", [
        [(-.649, -.245, 1.359), (-.50, -.245, 1.383),
         (0, -.245, 1.394), (.50, -.245, 1.383), (.649, -.245, 1.359)],
        [(-.649, .88, 1.359), (-.50, .88, 1.383),
         (0, .88, 1.394), (.50, .88, 1.383), (.649, .88, 1.359)]
    ], paint)
    body = h.join("Body", [lower, cabin])
    axle_y = [-1.1655, 1.3055]
    for y in axle_y:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=.302, depth=1.95,
            location=(0, y, .28), rotation=(0, math.pi/2, 0))
        cutter = bpy.context.object
        bpy.context.view_layer.objects.active = body
        mod = body.modifiers.new("Wheel aperture", "BOOLEAN")
        mod.operation = next(i.identifier for i in
                             mod.bl_rna.properties["operation"].enum_items
                             if i.identifier == "DIFFERENCE")
        mod.object = cutter
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter, do_unlink=True)
    body = h.join("Body", [body, crown])
    wheels = [h.wheel("Wheel"+side+str(i), s*.713, y, rubber, silver)
              for side, s in [("L", -1), ("R", 1)]
              for i, y in enumerate(axle_y)]
    bumpers = []
    # Rounded bumper plan, with short returns at the corners.
    for end in [-1, 1]:
        plan = [(-.752, end*1.665), (-.774, end*1.744),
                (-.690, end*1.837), (-.51, end*1.852),
                (.51, end*1.852), (.690, end*1.837),
                (.774, end*1.744), (.752, end*1.665)]
        bumpers.append(h.loft("Bumper", [
            [(x*.97, y*.994, .30) for x, y in plan],
            [(x, y, .40) for x, y in plan],
            [(x, y, .565) for x, y in plan]], black))
    for s in [-1, 1]:
        bumpers.append(h.box("SideStrip", (s*.797, .18, .487),
                             (.014, 2.09, .035), black))
        for y in [.20, 1.04]:
            bumpers.append(h.box("Handle", (s*.798, y, .817),
                                 (.018, .15, .038), black))
        # Five-door division, subordinate to the silhouette at sprite size.
        bumpers.append(h.panel("DoorDivision",
                              [(s*.797, .305, .24), (s*.797, .315, .85),
                               (s*.797, .324, .85), (s*.797, .314, .24)],
                              black, (s, 0, 0), .001, .001))
    h.join("Bumpers", bumpers)
    headlights = []
    for s in [-1, 1]:
        headlights.append(h.panel(
            "Headlamp", [(s*.34, -1.832, .586), (s*.696, -1.813, .587),
                         (s*.674, -1.813, .779), (s*.405, -1.832, .775)],
            head, (0, -1, .08), .012))
        headlights.append(h.panel(
            "FrontIndicator", [(s*.697, -1.813, .587), (s*.761, -1.720, .608),
                               (s*.747, -1.713, .771), (s*.674, -1.813, .779)],
            head, (s*.7, -.7, 0), .012))
    h.join("Headlamps", headlights)
    tails = []
    for s in [-1, 1]:
        # Reference b: broad outer red cluster wrapping onto the rear quarter.
        plan = [(s*.475, 1.802), (s*.690, 1.803), (s*.755, 1.719),
                (s*.773, 1.549), (s*.753, 1.548), (s*.734, 1.710),
                (s*.680, 1.783), (s*.475, 1.782)]
        tails.append(h.loft("TailWrap", [
            [(x, y, .586) for x, y in plan],
            [(x, y, .814) for x, y in plan]], red))
        tails.append(h.box("TailIndicator", (s*.586, 1.811, .627),
                           (.208, .010, .065), amber))
    h.join("Taillamps", tails)
    # The narrow rounded grille opening and the raised Renault diamond above
    # its centre follow a/c/d, rather than enlarging it into a modern grille.
    grille = [h.panel(
        "GrilleOpening", [(-.349, -1.815, .573), (-.43, -1.810, .614),
                          (-.395, -1.812, .644), (.395, -1.812, .644),
                          (.43, -1.810, .614), (.349, -1.815, .573)],
        black, (0, -1, 0), .006)]
    grille.append(h.box("GrilleSlat", (0, -1.827, .605),
                        (.717, .009, .009), silver))
    outer = [(0, .788), (.043, .731), (0, .674), (-.043, .731)]
    inner = [(0, .766), (.024, .731), (0, .696), (-.024, .731)]
    v = [(x, -1.827, z) for x, z in outer+inner]
    grille.append(h.mesh("Diamond", v,
                         [(i, (i+1)%4, (i+1)%4+4, i+4) for i in range(4)],
                         silver))
    h.join("Grille", grille)
    h.join("Plates", [
        h.box("FrontPlate", (0, -1.853, .438), (.37, .003, .105), white),
        h.box("RearPlate", (0, 1.853, .443), (.37, .003, .105), yellow)])
    h.join("Mirrors", [
        h.box("MirrorL", (-.770, -.788, .959), (.076, .159, .093), black),
        h.box("MirrorR", (.770, -.788, .959), (.076, .159, .093), black)])
    # Build glazing LAST. Every face is offset 0.015 m along the normal to
    # its exact supporting plane. Panels remain disconnected closed islands.
    windows = []
    def wind_y(z):
        return -.945+(z-.88)*.553/.433
    windows.append(h.panel(
        "Windscreen", [(-.708, wind_y(.925), .925), (.708, wind_y(.925), .925),
                       (.607, wind_y(1.284), 1.284),
                       (-.607, wind_y(1.284), 1.284)],
        glass, (0, -.433, .553)))
    def side(s, yz):
        return [(s*side_x(z), y, z) for y, z in yz]
    for s in [-1, 1]:
        windows.append(h.panel(
            "FrontDoorGlass", side(s, [(-.814, .925), (.275, .925),
                                       (.275, 1.312), (-.255, 1.312),
                                       (-.371, 1.278)]),
            glass, (s, 0, .255)))
        windows.append(h.panel(
            "RearDoorGlass", side(s, [(.358, .925), (1.336, .934),
                                      (1.353, .991), (.998, 1.281),
                                      (.852, 1.312), (.358, 1.312)]),
            glass, (s, 0, .255)))
    def hatch_y(z):
        return 1.73-(z-.88)*.66/.433
    windows.append(h.panel(
        "RearWindow", [(-.665, hatch_y(.958), .958),
                       (.665, hatch_y(.958), .958),
                       (.607, hatch_y(1.284), 1.284),
                       (-.607, hatch_y(1.284), 1.284)],
        glass, (0, .433, .66)))
    glazing = h.join("Glazing", windows)
    glazing["panel_gap_metres"] = .015
    glazing["panel_count"] = 6
    bpy.context.scene.unit_settings.scale_length = 1
    bpy.context.view_layer.update()
    objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    points = [o.matrix_world@Vector(c) for o in objects for c in o.bound_box]
    print("RENAULT_CLIO", len(objects), "bbox",
          [round(max(p[i] for p in points)-min(p[i] for p in points), 6)
           for i in range(3)])
    return objects
