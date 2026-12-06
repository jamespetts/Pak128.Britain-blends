# b12_extract.py -- export one object to .dae without touching the file (2.79).
#
# Blender 2.79 headless. Opens a blend, deletes every mesh except the named
# one, exports the remainder to scratch .dae, QUITS WITHOUT SAVING.
# Pure transfer: no vertex is modified. Usage:
#   blender.exe -b <src.blend> -P b12_extract.py -- <ObjName> <out.dae>

import bpy
import json
import os
import sys


def fail(msg):
    print("EXTRACT_ERROR: " + msg)
    sys.exit(2)


def main():
    a = list(sys.argv)
    if "--" not in a:
        fail("need <ObjName> <out.dae>")
    r = a[len(a) - a[::-1].index("--"):]
    if len(r) != 2 or not r[1].lower().endswith(".dae"):
        fail("need <ObjName> <out.dae>")
    name, out = r
    if not os.path.isabs(out):
        fail("output must be absolute: " + out)
    if bpy.data.objects.get(name) is None:
        fail("object missing: " + name)
    keep_npol = len(bpy.data.objects[name].data.polygons)
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.name != name:
            me = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if me.users == 0:
                bpy.data.meshes.remove(me)
    bpy.ops.wm.collada_export(filepath=out)
    if not os.path.isfile(out):
        fail("export produced no file: " + out)
    print("EXTRACT_JSON " + json.dumps({"object": name, "npol": keep_npol},
                                       sort_keys=True))
    print("EXTRACT_OK " + out + " (blend NOT saved)")


main()
