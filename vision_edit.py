# vision_edit.py -- the "act" half of the see-act loop.
#
# Blender 2.79 headless. Operates on a WORKING COPY and saves it; refuses to
# overwrite the source blend. Every change prints before/after world bboxes so
# the edit is bound to numbers as well as to a render.
#
# Invocation:
#   blender.exe -b <src.blend> -P vision_edit.py -- <out.blend> <op> [args]
#
# Ops:
#   move   <name> <dx> <dy> <dz>     translate in world units
#   scale  <name> <sx> <sy> <sz>     scale about the object's own origin
#   delete <name>                    remove the object
#   dup    <name> <newname>          duplicate in place
#
# <name> is a substring; exactly one object must match unless --all is given.
#
# Safety: refuses relative paths, refuses a non-.blend output, refuses to write
# onto the source path, args only after the LAST '--'.

import bpy
import sys
import os
from mathutils import Vector, Matrix

RIG_NAMES = ("Camera", "Sphere", "Sun", "Lamp")


def script_args():
    a = list(sys.argv)
    if "--" in a:
        return a[len(a) - a[::-1].index("--"):]
    return []


def fail(msg):
    print("VISION_EDIT_ERROR: " + msg)
    sys.exit(2)


def wbbox(ob):
    bl = [ob.matrix_world * Vector(c) for c in ob.bound_box]
    lo = [min(v[i] for v in bl) for i in range(3)]
    hi = [max(v[i] for v in bl) for i in range(3)]
    return lo, hi


def fmt(lo, hi):
    return ("(%.4f,%.4f,%.4f)->(%.4f,%.4f,%.4f)"
            % (lo[0], lo[1], lo[2], hi[0], hi[1], hi[2]))


def match(name, allow_all):
    hits = [o for o in bpy.context.scene.objects
            if o.type == "MESH" and o.name not in RIG_NAMES and name in o.name]
    if not hits:
        fail("no mesh object matches %r" % name)
    if len(hits) > 1 and not allow_all:
        fail("%r matches %d objects: %s (use --all)"
             % (name, len(hits), ", ".join(h.name for h in hits)))
    return hits


def main():
    args = script_args()
    if len(args) < 2:
        fail("need <out.blend> <op> [args]")
    out = args[0]
    op = args[1]
    rest = [a for a in args[2:] if a not in ("--all", "--inplace")]
    allow_all = "--all" in args[2:]
    inplace = "--inplace" in args[2:]

    src = bpy.data.filepath
    if not os.path.isabs(out):
        fail("output path must be absolute: " + out)
    if not out.lower().endswith(".blend"):
        fail("refusing non-.blend output: " + out)
    if (not inplace and
            os.path.normcase(os.path.abspath(out)) == os.path.normcase(os.path.abspath(src))):
        fail("refusing to overwrite the source blend (pass --inplace to allow): " + out)

    bpy.context.scene.update()

    if op == "delete":
        if len(rest) != 1:
            fail("delete <name>")
        for ob in match(rest[0], allow_all):
            lo, hi = wbbox(ob)
            print("EDIT delete %s bbox %s" % (ob.name, fmt(lo, hi)))
            bpy.data.objects.remove(ob, do_unlink=True)
    elif op == "move":
        if len(rest) != 4:
            fail("move <name> <dx> <dy> <dz>")
        d = Vector([float(rest[1]), float(rest[2]), float(rest[3])])
        for ob in match(rest[0], allow_all):
            lo, hi = wbbox(ob)
            want = fmt([lo[i] + d[i] for i in range(3)],
                       [hi[i] + d[i] for i in range(3)])
            # World-space translation. Post-multiplying by a translation matrix
            # would move the object along its OWN local axes instead, which
            # silently under-delivers on rotated objects.
            m = ob.matrix_world.copy()
            m.translation = m.translation + d
            ob.matrix_world = m
            bpy.context.scene.update()
            lo2, hi2 = wbbox(ob)
            got = fmt(lo2, hi2)
            print("EDIT move %s  want %s  got %s  %s" % (
                ob.name, want, got, "OK" if got == want else "*** MISMATCH ***"))
    elif op == "scale":
        if len(rest) != 4:
            fail("scale <name> <sx> <sy> <sz>")
        s = [float(rest[1]), float(rest[2]), float(rest[3])]
        for ob in match(rest[0], allow_all):
            lo, hi = wbbox(ob)
            c = [(lo[i] + hi[i]) * 0.5 for i in range(3)]
            e = [hi[i] - lo[i] for i in range(3)]
            ob.scale = [ob.scale[0] * s[0], ob.scale[1] * s[1], ob.scale[2] * s[2]]
            bpy.context.scene.update()
            lo2, hi2 = wbbox(ob)
            e2 = [hi2[i] - lo2[i] for i in range(3)]
            print("EDIT scale %s  before %s (extent %.3f,%.3f,%.3f)" % (
                ob.name, fmt(lo, hi), e[0], e[1], e[2]))
            print("EDIT scale %s  after  %s (extent %.3f,%.3f,%.3f)" % (
                ob.name, fmt(lo2, hi2), e2[0], e2[1], e2[2]))
    elif op == "dup":
        if len(rest) != 2:
            fail("dup <name> <newname>")
        for ob in match(rest[0], allow_all):
            new = ob.copy()
            new.data = ob.data.copy()
            new.name = rest[1]
            bpy.context.scene.objects.link(new)
            for i in range(len(ob.layers)):
                new.layers[i] = ob.layers[i]
            bpy.context.scene.update()
            lo, hi = wbbox(new)
            print("EDIT dup %s -> %s bbox %s" % (ob.name, new.name, fmt(lo, hi)))
    else:
        fail("unknown op: " + op)

    bpy.ops.wm.save_as_mainfile(filepath=out)
    if not os.path.isfile(out):
        fail("save produced no file: " + out)
    print("VISION_EDIT_OK wrote " + out)


main()
