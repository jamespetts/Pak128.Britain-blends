"""Orthographic reference render helper for Blender 4.5 work sessions.

Produces clean, flat-shaded, silhouette-friendly orthographic views of a car
so that geometry can be compared directly with reference photographs.

Usage (inside execute_blender_code):
    exec(open(SRC).read())
    shoot(objs, path, azim_deg, elev_deg, size)
"""
import bpy
import math
from mathutils import Vector


def _scene_bbox(objs):
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type != 'MESH':
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i])
                mx[i] = max(mx[i], w[i])
    return mn, mx


def shoot(objs, path, azim_deg=0.0, elev_deg=0.0, size=700, ortho_pad=1.06,
          bg=(1, 1, 1), hide_others=True, flat_colour=(0.55, 0.55, 0.55),
          colour_type='SINGLE'):
    """Render an orthographic view.

    azim_deg: 0 = looking from -X (the model's left side), 90 = from -Y (front).
    elev_deg: 0 = level with the car, positive = looking down.
    """
    sc = bpy.context.scene
    mn, mx = _scene_bbox(objs)
    ctr = (mn + mx) * 0.5
    span = max((mx - mn).x, (mx - mn).y, (mx - mn).z)

    # camera
    cam_data = bpy.data.cameras.get('OV_Cam') or bpy.data.cameras.new('OV_Cam')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = span * ortho_pad * 1.14
    cam = bpy.data.objects.get('OV_Cam')
    if cam is None:
        cam = bpy.data.objects.new('OV_Cam', cam_data)
        sc.collection.objects.link(cam)
    cam.data = cam_data

    a = math.radians(azim_deg)
    e = math.radians(elev_deg)
    d = 20.0
    cam.location = ctr + Vector((math.cos(a) * math.cos(e) * d,
                                 math.sin(a) * math.cos(e) * d,
                                 math.sin(e) * d))
    # aim at centre
    direction = ctr - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam

    # world / background
    if sc.world is None:
        sc.world = bpy.data.worlds.new('OV_World')
    sc.world.use_nodes = True
    bgn = sc.world.node_tree.nodes.get('Background')
    if bgn:
        bgn.inputs[0].default_value = (bg[0], bg[1], bg[2], 1.0)
        bgn.inputs[1].default_value = 1.0

    # engine
    try:
        sc.render.engine = 'BLENDER_WORKBENCH'
    except TypeError:
        pass
    sh = sc.display.shading
    sh.light = 'FLAT'
    sh.color_type = colour_type
    sh.single_color = flat_colour
    sh.show_backface_culling = False
    sh.show_cavity = False
    sh.show_object_outline = False
    sh.background_type = 'VIEWPORT'
    sh.background_color = bg

    # hide the rest of the scene (rig, ground, environment)
    hidden = []
    if hide_others:
        keep = set(o.name for o in objs)
        for o in sc.objects:
            if o.type in {'MESH', 'LIGHT', 'CAMERA'} and o.name not in keep and o.name != 'OV_Cam':
                if not o.hide_render:
                    o.hide_render = True
                    hidden.append(o)
    try:
        sc.render.resolution_x = size
        sc.render.resolution_y = size
        sc.render.resolution_percentage = 100
        sc.render.film_transparent = False
        sc.render.image_settings.file_format = 'PNG'
        sc.render.image_settings.color_mode = 'RGB'
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    finally:
        for o in hidden:
            o.hide_render = False
    return path


def shoot_set(objs, prefix, size=700):
    p = []
    p.append(shoot(objs, prefix + 'side.png', azim_deg=180, elev_deg=0, size=size))
    p.append(shoot(objs, prefix + 'rear34.png', azim_deg=38, elev_deg=12, size=size))
    p.append(shoot(objs, prefix + 'rear.png', azim_deg=90, elev_deg=6, size=size))
    p.append(shoot(objs, prefix + 'front34.png', azim_deg=-42, elev_deg=12, size=size))
    p.append(shoot(objs, prefix + 'front.png', azim_deg=-90, elev_deg=6, size=size))
    p.append(shoot(objs, prefix + 'top.png', azim_deg=180, elev_deg=90, size=size))
    return p
