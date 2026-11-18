# stageB_car_shift.py -- translate a prepared Stage B vehicle laterally before rendering.
#
# Tracked pipeline tooling (AGENTS.md hard rule 7). stageB_car_prepare.py centres the
# combined bounding box. That is wrong for an asymmetric vehicle such as a motorcycle
# and sidecar outfit, where the motorcycle must sit at the tile centre and the chair
# overhangs to one side. Run with Blender 2.79:
#   blender --background <prepared.blend> --python stageB_car_shift.py -- \
#       <ObjectPrefix> <dx_pak_units> <abs-out.blend>
#
# Translate-only: this changes object locations, never scale or mesh data. Record the
# value in the object's .dat header so the render can be reproduced.

import bpy
import sys

argv = sys.argv
sep = argv.index("--")
PREFIX, DX, OUT = argv[sep + 1], float(argv[sep + 2]), argv[sep + 3]

n = 0
for ob in bpy.data.objects:
    if ob.name.startswith(PREFIX):
        ob.location = (ob.location[0] + DX, ob.location[1], ob.location[2])
        n += 1
bpy.context.scene.update()
print("SHIFTED %d objects by %.4f" % (n, DX))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED " + OUT)
