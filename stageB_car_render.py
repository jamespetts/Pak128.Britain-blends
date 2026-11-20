# stageB_car_render.py -- render the 8 road views of a car working copy in each of a
# list of paint colours.
#
# Tracked pipeline tooling (AGENTS.md hard rule 7). Run with Blender 2.79:
#   blender --background <working.blend> --python stageB_car_render.py -- \
#       <ObjectPrefix> <image_stem> <colours.json>
# colours.json is [[name, [r, g, b]], ...]; the paint material is <ObjectPrefix>Paint.
# Images are written next to the working .blend as <image_stem>-<name>_<VIEW>.png.
# Rendering stays in 2.79; the 4.5 file is the metres master. See New/ai/graphics/
# ai-pipeline.md.

import bpy
import sys
import json

RENDER_SCRIPT = r"C:\Users\James E. Petts\Documents\Development\Simutrans\PakBritain sources\Git Blends\Pak128.Britain-blends\render_SimutransRender_pak128Britain-65.py"

argv = sys.argv
sep = argv.index("--")
PREFIX = argv[sep + 1]
SLUG = argv[sep + 2]
COLOURS = json.load(open(argv[sep + 3]))

scene = bpy.context.scene
for i in range(20):
    scene.layers[i] = (i in (0, 1, 2))
for name in ("Camera", "Lamp.001", "Sphere"):
    ob = bpy.data.objects.get(name)
    if ob is not None and ob.animation_data is not None:
        ob.animation_data_clear()

src = open(RENDER_SCRIPT, "rb").read().decode("utf-8")
ns = {"__name__": "__main__"}
exec(compile(src, RENDER_SCRIPT, "exec"), ns)

paint = bpy.data.materials.get(PREFIX + "Paint")
if paint is None:
    raise RuntimeError("paint material not found: " + PREFIX + "Paint")

# Pakset convention: glazing is pure black, lightness zero. Force every glass or
# glazing material to (0, 0, 0) so no builder's dark grey or blue-grey reaches the
# sprites. [USER-DIRECTION:2026-11-16]
for mat in bpy.data.materials:
    name = mat.name.lower()
    if "glass" in name or "glaz" in name:
        mat.diffuse_color = (0.0, 0.0, 0.0)
        mat.specular_color = (0.0, 0.0, 0.0)
        mat.specular_intensity = 0.0
        mat.roughness = 1.0
        mat.ambient = 0.0
        mat.emit = 0.0
        mat.use_shadeless = True
        print("GLAZING_BLACK %s diffuse=%s spec=%s shadeless=%s"
              % (mat.name, tuple(mat.diffuse_color),
                 mat.specular_intensity, mat.use_shadeless))

for colour, rgb in COLOURS:
    paint.diffuse_color = (rgb[0], rgb[1], rgb[2])
    scene.image_name = SLUG + "-" + colour
    scene.op_list = "1"
    print("RENDER_COLOUR %s %s" % (colour, rgb))
    bpy.ops.scene.simurender_render_views()

print("RENDER_ALL_DONE")
