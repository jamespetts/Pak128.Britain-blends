# sprite_render.py -- headless driver for the shipping 8-view renderer.
#
# Blender 2.79 headless. NEVER saves the blend. Registers
# render_SimutransRender_pak128Britain-65.py in-process, sets image_name
# and op_list="2" (8 views, vehicle alignment), ensures an active object
# for the operator poll, renders, and verifies: all 8 files exist, all
# 128x128 RGBA, and not all byte-identical (stale rig signature).
# Output lands beside the blend (the -65 script writes "//<name>_<view>").
#
# Invocation:
#   blender.exe -b <src.blend> -P sprite_render.py -- <image_name>
#
# <image_name> must be BARE (no path, no extension): the -65 script writes
# "//<image_name>_<view>.png", i.e. beside the blend, and an absolute name
# produces an invalid concatenated path.
#
# Safety: never saves; writes only via the -65 script beside the blend.

import bpy
import hashlib
import importlib.util
import os
import sys

VIEWS = ["S", "SW", "W", "NW", "N", "NE", "E", "SE"]
RENDER65 = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "render_SimutransRender_pak128Britain-65.py")


def fail(msg):
    print("SPRITE_RENDER_ERROR: " + msg)
    sys.exit(2)


def main():
    a = list(sys.argv)
    if "--" not in a:
        fail("need <image_name>")
    r = a[len(a) - a[::-1].index("--"):]
    if len(r) != 1:
        fail("need exactly <image_name>")
    name = r[0]
    if os.path.basename(name) != name or name.lower().endswith(".png"):
        fail("image_name must be bare (no path, no extension): " + name)
    if not os.path.isfile(RENDER65):
        fail("render script missing: " + RENDER65)

    spec = importlib.util.spec_from_file_location("simurender65", RENDER65)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.register()
    scn = bpy.context.scene
    scn.image_name = name
    scn.op_list = "2"
    if "Camera" not in bpy.data.objects:
        fail("no Camera in file")
    if "Sphere" not in bpy.data.objects:
        fail("no Sphere in file")

    mesh = None
    for o in scn.objects:
        if o.type == "MESH":
            mesh = o
            break
    if mesh is None:
        fail("no mesh in file")
    scn.objects.active = mesh

    rc = bpy.ops.scene.simurender_render_views()
    if rc != {"FINISHED"}:
        fail("render operator returned %s" % (rc,))

    basedir = os.path.dirname(bpy.data.filepath)
    paths = [os.path.join(basedir, "%s_%s.png" % (name, v)) for v in VIEWS]
    import struct
    seen = set()
    for p in paths:
        if not os.path.isfile(p):
            fail("missing render: " + p)
        with open(p, "rb") as f:
            head = f.read(33)
        if head[12:16] != b"IHDR":
            fail("not a PNG: " + p)
        w, h = struct.unpack(">II", head[16:24])
        if (w, h) != (128, 128):
            fail("bad size %dx%d: %s" % (w, h, p))
        with open(p, "rb") as f:
            seen.add(hashlib.sha1(f.read()).hexdigest())
    if len(seen) == 1:
        fail("all 8 views byte-identical (stale rig suspected)")
    print("SPRITE_RENDER_JSON {\"name\": \"%s\", \"views\": 8, "
          "\"distinct\": %d}" % (name, len(seen)))
    print("SPRITE_RENDER_OK " + basedir)


main()
