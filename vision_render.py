# vision_render.py -- diagnostic view renderer for the see-act loop.
#
# Blender 2.79 headless. NEVER saves the blend it opens.
# Renders large, auto-framed, clay-shaded orthographic views that a vision
# model can actually read, instead of 128px game sprites.
#
# Invocation:
#   blender.exe -b <file.blend> -P vision_render.py -- <outdir> <tag> [options]
#
# Options:
#   --views S,SW,W          comma list, or ALL (default: ALL eight)
#   --res 900x675           default 900x675
#   --isolate NameA,NameB   show ONLY these objects (comma separated substrings)
#   --wire                  overlay wireframe on the clay pass
#   --smooth                smooth-shade for curvature inspection only
#                          (never for final art; see ai-pipeline error 16)
#   --flat                  force use_smooth=False on every polygon
#   --margin 1.06           framing margin multiplier
#   --aa 11                 antialiasing samples (2,3,5,6,8,11,16)
#   --layers 0,3           review only these zero-based layers (default: all)
#   --elev 0|30|60|90      camera elevation; 60 = shipped views, 0 = true elevation, 90 = plan
#   --materials             keep the model's own materials (no clay override)
#   --report                also write <tag>_report.txt with scene anatomy
#
# Safety: all output paths absolute, PNG-only, args taken only from sys.argv
# after the LAST '--'.

import bpy
import sys
import os
from math import radians
from mathutils import Vector

# View geometry copied from render_SimutransRender_pak128Britain-65.py.
# (camera rotation_euler Z azimuth deg, sun rotation_euler Z deg)
VIEWS = {
    "S":  45.0, "SW": 90.0, "W": 135.0, "NW": 180.0,
    "N":  225.0, "NE": 270.0, "E": 315.0, "SE": 360.0,
}
ALL_VIEWS = ["S", "SW", "W", "NW", "N", "NE", "E", "SE"]
RIG_NAMES = ("Camera", "Sphere", "Sun", "Lamp")


def script_args():
    """Args strictly after the LAST '--' (defends against pre-'-' flag leakage)."""
    a = list(sys.argv)
    if "--" in a:
        return a[len(a) - a[::-1].index("--"):]
    return []


def fail(msg):
    print("VISION_RENDER_ERROR: " + msg)
    sys.exit(2)


def enable_scene_layers(which):
    """2.79: scene.layers is a plain bool array.

    The 2.79 Collada exporter silently skips objects on invisible layers, so
    EXPORT must have every layer on. For VISUAL REVIEW that is wrong: upper
    layers hold measurement aids, temporary objects and livery variants
    (ai-pipeline error 3), and they contaminate the read. Pass an explicit
    zero-based index list to review only what the model really contains.
    """
    scn = bpy.context.scene
    if which is None:
        n = 0
        for i in range(len(scn.layers)):
            if not scn.layers[i]:
                scn.layers[i] = True
                n += 1
        print("VISION: enabled all %d scene layers (%d were off)" % (len(scn.layers), n))
    else:
        keep = set(int(v) for v in which)
        for i in range(len(scn.layers)):
            scn.layers[i] = i in keep
        print("VISION: only layers %s enabled of %d" % (
            ",".join(str(i) for i in sorted(keep)), len(scn.layers)))


def target_objects(isolate):
    out = []
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH":
            continue
        if isolate is None:
            if ob.name in RIG_NAMES:
                continue
            out.append(ob)
        else:
            for pat in isolate:
                if pat in ob.name:
                    out.append(ob)
                    break
    return out


def world_bbox(objs):
    lo = Vector((1e18, 1e18, 1e18))
    hi = Vector((-1e18, -1e18, -1e18))
    found = False
    for ob in objs:
        if ob.type != "MESH":
            continue
        found = True
        for c in ob.bound_box:
            w = ob.matrix_world * Vector(c)
            for i in range(3):
                lo[i] = min(lo[i], w[i])
                hi[i] = max(hi[i], w[i])
    if not found:
        fail("no mesh objects matched")
    return lo, hi


def ensure_clay(use_materials=False):
    """2.79 render layers expose material_override, so clay is non-destructive:
    the model's own materials are never touched. With --materials the override
    is cleared instead, giving a high-resolution view of the real livery."""
    scn = bpy.context.scene
    clay = bpy.data.materials.get("VISION_CLAY")
    if use_materials:
        for rl in scn.render.layers:
            rl.use = True
            rl.material_override = None
            rl.use_sky = False
            rl.use_ao = True
        return None
    if clay is None:
        clay = bpy.data.materials.new("VISION_CLAY")
    clay.use_nodes = False
    clay.diffuse_color = (0.58, 0.58, 0.61)  # 2.79 takes 3 components
    clay.use_shadeless = False
    clay.specular_intensity = 0.12
    for rl in scn.render.layers:
        rl.use = True
        rl.material_override = clay
        # 2.79 has no RenderSettings.film_transparent. Unchecking the layer's
        # "Sky" is the 2.79 way to get a transparent background; the suns below
        # then carry all the light.
        rl.use_sky = False
        rl.use_ao = True
    return clay


def ensure_rig():
    """Fresh camera and two suns, so the model rig cannot skew a reading."""
    scn = bpy.context.scene

    cam = bpy.data.objects.get("Camera")
    if cam is None or cam.type != "CAMERA":
        cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
        scn.objects.link(cam)
    cam.rotation_mode = "XYZ"
    cam.data.type = "ORTHO"
    scn.camera = cam

    # Lights are created here but AIMED per view by aim_lights(), so that the
    # key/fill relationship is identical in every view. A world-fixed rig makes
    # the same surface lit in one view and shadowed in another.
    for nm in ("VIS_SUN_KEY", "VIS_SUN_FILL", "VIS_AMB_A", "VIS_AMB_B"):
        ob = bpy.data.objects.get(nm)
        if ob is None:
            ob = bpy.data.objects.new(nm, bpy.data.lamps.new(nm, type="SUN"))
            scn.objects.link(ob)
        ob.data.type = "SUN"
        ob.rotation_mode = "XYZ"
        ob.hide_render = False
        ob.location = (0.0, 0.0, 20.0)

    if scn.world is None:
        scn.world = bpy.data.worlds.new("VISION_WORLD")
    scn.world.use_nodes = True
    bg = scn.world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs[0].default_value = (0.55, 0.57, 0.62, 1.0)
        bg.inputs[1].default_value = 0.70
    return cam


# All rotations are "degrees from straight down". 0 = straight down,
# 90 = horizontal, >90 = shining UP from below the horizon. Anything above 90
# inverts the normal top-to-bottom falloff and destroys curvature cues, so
# every light below is kept under 90.
LIGHTS = (
    # name        energy  elev  azimuth offset from view
    ("VIS_SUN_KEY", 1.60,  50.0, -35.0),
    ("VIS_SUN_FILL", 0.40, 65.0,  60.0),
    ("VIS_AMB_A",    0.18, 80.0, 145.0),
    ("VIS_AMB_B",    0.18, 80.0, -145.0),
)


def aim_lights(view_az_deg):
    """Place the rig relative to the camera so every view is lit identically."""
    for nm, energy, elev, az_off in LIGHTS:
        ob = bpy.data.objects.get(nm)
        if ob is None:
            continue
        ob.data.energy = energy
        ob.rotation_euler = (radians(elev), 0.0, radians(view_az_deg + az_off))


def setup_render(res_x, res_y, aa):
    scn = bpy.context.scene
    scn.render.engine = "BLENDER_RENDER"
    scn.render.resolution_x = res_x
    scn.render.resolution_y = res_y
    scn.render.resolution_percentage = 100
    scn.render.image_settings.file_format = "PNG"
    scn.render.image_settings.color_mode = "RGBA"
    scn.render.use_file_extension = True
    scn.render.use_antialiasing = True
    # 2.79 exposes antialiasing_samples as a string enum: 2,3,5,6,8,11,16
    scn.render.antialiasing_samples = str(aa)
    scn.render.use_simplify = False
    scn.render.use_border = False
    scn.render.use_crop_to_border = False
    scn.render.use_single_layer = False
    scn.render.use_sequencer = False
    scn.render.use_compositing = False
    # Stale keyframed actions on camera/sun defeat direct transform assignment.
    for ob in scn.objects:
        if ob.animation_data:
            ob.animation_data_clear()
    print("VISION: engine=%s res=%dx%d aa=%s" % (
        scn.render.engine, res_x, res_y, scn.render.antialiasing_samples))


def frame_view(cam, lo, hi, res_x, res_y, az_deg, margin, elev_deg=60.0):
    """Place an ORTHO camera on the requested view angle, auto-fitted to bbox.
    elev 60 + the pipeline azimuths reproduce the shipped 3/4 views; elev 0
    gives true side/front elevations and elev 90 a plan view, which the eight
    fixed shipped angles cannot express."""
    cam.rotation_euler = (radians(90.0 - elev_deg), 0.0, radians(az_deg))
    cam.location = (0.0, 0.0, 0.0)
    bpy.context.scene.update()

    M = cam.matrix_world.inverted()
    xs, ys = [], []
    for ix in (lo.x, hi.x):
        for iy in (lo.y, hi.y):
            for iz in (lo.z, hi.z):
                v = M * Vector((ix, iy, iz))
                xs.append(v.x)
                ys.append(v.y)
    half_w = (max(xs) - min(xs)) * 0.5
    half_h = (max(ys) - min(ys)) * 0.5

    if res_x >= res_y:
        need = max(2.0 * half_w, 2.0 * half_h * (float(res_x) / float(res_y)))
    else:
        need = max(2.0 * half_h, 2.0 * half_w * (float(res_y) / float(res_x)))
    cam.data.ortho_scale = max(need * margin, 0.001)

    centre = (lo + hi) * 0.5
    extent = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z, 0.001)
    dist = extent * 4.0 + 10.0
    back = (cam.matrix_world.to_3x3() * Vector((0.0, 0.0, 1.0))).normalized()
    cam.location = centre + back * dist
    cam.data.clip_start = 0.05
    cam.data.clip_end = dist + extent * 6.0 + 20.0
    bpy.context.scene.update()
    return cam.data.ortho_scale


def layer_indices(ob):
    try:
        return ",".join(str(i) for i, v in enumerate(ob.layers) if v) or "-"
    except Exception:
        return "?"


def report(path, objs, lo, hi):
    scn = bpy.context.scene
    L = []
    L.append("SCENE ANATOMY REPORT")
    L.append("blend: " + bpy.data.filepath)
    L.append("objects total: %d ; meshes in scope: %d" % (len(scn.objects), len(objs)))
    L.append("bbox lo : %.4f %.4f %.4f" % (lo.x, lo.y, lo.z))
    L.append("bbox hi : %.4f %.4f %.4f" % (hi.x, hi.y, hi.z))
    L.append("size    : %.4f %.4f %.4f" % (hi.x - lo.x, hi.y - lo.y, hi.z - lo.z))
    L.append("render layers: %d ; scene layers: %d" % (len(scn.render.layers), len(scn.layers)))
    L.append("engine=%s res=%dx%d aa=%s use_sky=%s" % (
        scn.render.engine, scn.render.resolution_x, scn.render.resolution_y,
        scn.render.antialiasing_samples, scn.render.layers[0].use_sky))
    L.append("")
    L.append("name | type | verts | faces | smooth | layers | worldbbox lo->hi | materials")
    for ob in sorted(scn.objects, key=lambda o: o.name):
        try:
            mw = ob.matrix_world
            bl = [mw * Vector(c) for c in ob.bound_box]
            blo = [min(v[i] for v in bl) for i in range(3)]
            bhi = [max(v[i] for v in bl) for i in range(3)]
            bs = "(%.2f,%.2f,%.2f)->(%.2f,%.2f,%.2f)" % (
                blo[0], blo[1], blo[2], bhi[0], bhi[1], bhi[2])
        except Exception:
            bs = "(n/a)"
        if ob.type == "MESH":
            nv = len(ob.data.vertices)
            nf = len(ob.data.polygons)
            mats = ",".join(m.name for m in ob.data.materials if m)
            sm = sum(1 for p in ob.data.polygons if p.use_smooth)
        else:
            nv = nf = sm = 0
            mats = ""
        L.append("%s | %s | %d | %d | %d | %s | %s | %s" % (
            ob.name, ob.type, nv, nf, sm, layer_indices(ob), bs, mats))
    with open(path, "w") as f:
        f.write("\n".join(L) + "\n")
    print("VISION: wrote report " + path)


def main():
    args = script_args()
    if len(args) < 2:
        fail("need <outdir> <tag>")
    outdir, tag = args[0], args[1]
    if not os.path.isabs(outdir):
        fail("outdir must be absolute: " + outdir)

    opts = {"views": "ALL", "res": "900x675", "isolate": None, "wire": False,
            "flat": False, "margin": 1.06, "aa": 11, "report": False, "materials": False, "elev": None, "layers": None, "smooth": False}
    i = 2
    while i < len(args):
        k = args[i]
        if k == "--views" and i + 1 < len(args):
            opts["views"] = args[i + 1]; i += 2
        elif k == "--res" and i + 1 < len(args):
            opts["res"] = args[i + 1]; i += 2
        elif k == "--isolate" and i + 1 < len(args):
            opts["isolate"] = args[i + 1].split(","); i += 2
        elif k == "--margin" and i + 1 < len(args):
            opts["margin"] = float(args[i + 1]); i += 2
        elif k == "--aa" and i + 1 < len(args):
            opts["aa"] = int(args[i + 1]); i += 2
        elif k == "--wire":
            opts["wire"] = True; i += 1
        elif k == "--smooth":
            opts["smooth"] = True; i += 1
        elif k == "--flat":
            opts["flat"] = True; i += 1
        elif k == "--layers" and i + 1 < len(args):
            opts["layers"] = args[i + 1].split(","); i += 2
        elif k == "--elev" and i + 1 < len(args):
            opts["elev"] = float(args[i + 1]); i += 2
        elif k == "--materials":
            opts["materials"] = True; i += 1
        elif k == "--report":
            opts["report"] = True; i += 1
        else:
            fail("unrecognised arg: " + k)

    try:
        res_x, res_y = [int(v) for v in opts["res"].split("x")]
    except Exception:
        fail("bad --res, want WxH")
    views = ALL_VIEWS if opts["views"].upper() == "ALL" else \
            [v.strip().upper() for v in opts["views"].split(",")]
    for v in views:
        if v not in VIEWS:
            fail("unknown view: " + v)

    if not os.path.isdir(outdir):
        os.makedirs(outdir)

    enable_scene_layers(opts["layers"])
    setup_render(res_x, res_y, opts["aa"])

    objs = target_objects(opts["isolate"])
    if not objs:
        fail("no mesh objects in scope")
    print("VISION: %d mesh objects in scope" % len(objs))

    if opts["smooth"]:
        n = 0
        for ob in objs:
            for p in ob.data.polygons:
                if not p.use_smooth:
                    p.use_smooth = True
                    n += 1
        print("VISION: smooth-shaded %d polygons (DIAGNOSTIC ONLY)" % n)

    if opts["flat"]:
        n = 0
        for ob in objs:
            for p in ob.data.polygons:
                if p.use_smooth:
                    p.use_smooth = False
                    n += 1
        print("VISION: flattened %d polygons" % n)

    lo, hi = world_bbox(objs)
    print("VISION: bbox (%.3f,%.3f,%.3f) -> (%.3f,%.3f,%.3f)" % (
        lo.x, lo.y, lo.z, hi.x, hi.y, hi.z))

    keep = set(o.name for o in objs)
    hidden = 0
    for ob in bpy.context.scene.objects:
        # Isolate hides every out-of-scope object except lamps and cameras:
        # text/curve objects used to leak into every isolated render.
        if ob.name in keep or ob.hide_render:
            continue
        if ob.type in ("LAMP", "CAMERA"):
            continue
        ob.hide_render = True
        hidden += 1
    for o in objs:
        o.hide_render = False
    print("VISION: hid %d out-of-scope meshes" % hidden)

    if opts["report"]:
        report(os.path.join(outdir, tag + "_report.txt"), objs, lo, hi)

    if opts["wire"]:
        for ob in objs:
            for m in list(ob.modifiers):
                if m.type == "WIREFRAME":
                    ob.modifiers.remove(m)
            wf = ob.modifiers.new("VISION_WIRE", "WIREFRAME")
            wf.thickness = 0.016
            wf.use_replace = False
            wf.use_boundary = True

    ensure_clay(opts["materials"])
    cam = ensure_rig()

    for v in views:
        aim_lights(VIEWS[v])
        elev = opts["elev"] if opts["elev"] is not None else 60.0
        sc = frame_view(cam, lo, hi, res_x, res_y, VIEWS[v], opts["margin"], elev)
        path = os.path.join(outdir, "%s_%s.png" % (tag, v))
        if not path.lower().endswith(".png"):
            fail("refusing non-png output: " + path)
        bpy.context.scene.render.filepath = path
        print("VISION: render %s (ortho_scale=%.3f)" % (path, sc))
        bpy.ops.render.render(animation=False, write_still=True, layer="", scene="")
        if not os.path.isfile(path):
            fail("render produced no file: " + path)
    print("VISION_OK %d views" % len(views))


main()
