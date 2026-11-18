"""Metres-scale Workbench diagnostic captures; not pakset sprite rendering."""
import bpy
import os
import math
import json
from mathutils import Vector

REFERENCES = [
    ('1989-5door-knebworth', (-.72,-1,.14), 'ErmineWhite'),
    ('1988-vandenplas-front', (-.77,-1,.17), 'SilverLeaf'),
    ('1988-vandenplas-rear', (-.93,1,.17), 'SilverLeaf'),
    ('1987-cityx', (-.55,-1,.26), 'FlameRed'),
    ('1989-Austin-Metro-GS-1-3-jpg', (-.81,-1,.13), 'ZirconBlue'),
    ('Grey-Austin-Metro-jpg', (-.52,-1,.12), 'SilverLeaf'),
    ('1985-5dr-13', (-.98,-1,.25), 'ErmineWhite'),
    ('1985-metro-10L', (.70,1,.21), 'ErmineWhite'),
]
COLOURS = [
    ('FlameRed', (.52,.09,.09)), ('ZirconBlue',(.06,.10,.26)),
    ('ErmineWhite',(.86,.86,.82)), ('SilverLeaf',(.55,.56,.57))]


def enum_set(owner, prop, wanted):
    identifiers = [i.identifier for i in owner.bl_rna.properties[prop].enum_items]
    if wanted not in identifiers:
        raise RuntimeError((prop, identifiers))
    setattr(owner, prop, next(i for i in identifiers if i == wanted))


def setup():
    scene = bpy.context.scene
    if scene.render.engine != 'BLENDER_WORKBENCH':
        try:
            scene.render.engine = 'BLENDER_WORKBENCH'
        except TypeError as exc:
            raise RuntimeError(str(exc))
    cam = bpy.data.objects.get('MetroReviewCamera')
    if cam is None:
        cam = bpy.data.objects.new('MetroReviewCamera',bpy.data.cameras.new('MetroReviewCamera'))
        scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 65
    scene.render.resolution_x = 960
    scene.render.resolution_y = 700
    scene.render.resolution_percentage = 100
    enum_set(scene.render.image_settings,'file_format','PNG')
    enum_set(scene.display.shading,'light','STUDIO')
    enum_set(scene.display.shading,'color_type','MATERIAL')
    enum_set(scene.display.shading,'background_type','WORLD')
    if scene.world is None:
        scene.world = bpy.data.worlds.new('MetroReviewWorld')
    scene.world.color = (.18,.18,.18)
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.display.shading.show_specular_highlight = False
    scene.render.film_transparent = False
    return cam


def paint(rgb):
    mat = bpy.data.materials['AustinMetroMk2Paint']
    mat.diffuse_color = (*rgb,1)
    node = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value = (*rgb,1)


def capture(folder, name, direction, colour='SilverLeaf'):
    cam = setup()
    target = Vector((0,0,.70))
    cam.location = target + Vector(direction).normalized()*8.3
    cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
    paint(dict(COLOURS)[colour])
    bpy.context.scene.render.filepath = os.path.join(folder,'model-'+name+'-final.png')
    bpy.ops.render.render(write_still=True)


def reference_captures(folder):
    for name,direction,colour in REFERENCES:
        capture(folder,name,direction,colour)
    for name,rgb in COLOURS:
        capture(folder,'colour-'+name,(-.70,-1,.14),name)
    paint(dict(COLOURS)['FlameRed'])


def turn_captures(folder):
    for i in range(8):
        angle = i*math.pi/4
        capture(folder,'turn-%02d'%i,(math.sin(angle),-math.cos(angle),.38),'FlameRed')
    paint(dict(COLOURS)['FlameRed'])


def write_bounds(path, cb):
    rows = []
    for ob in sorted((o for o in bpy.data.objects if o.type == 'MESH'),key=lambda o:o.name):
        rows.append({'name':ob.name,'world_bounds_metres':cb.world_bbox(ob),
                     'vertices':len(ob.data.vertices),'faces':len(ob.data.polygons)})
    with open(path,'w') as f:
        json.dump(rows,f,indent=2)
