"""Rover Metro diagnostic reference captures, not pak sprites."""
import bpy
import os
import math
import json
from mathutils import Vector
import metro_review

REFERENCES = [
    ('paula-front',(0,-1,.13)),
    ('paula-side',(-1,-.03,.07)),
    ('paula-rear',(-.65,1,.16)),
    ('ref1-1990-Rover-Metro-1-1-S-27598245015-jpg',( .72,-1,.24)),
    ('ref2-1991-Rover-Metro-L-jpg',(.70,-1,.23)),
    ('ref6-Rover-Metro-Rio-red-jpg',(.75,-1,.24)),
]
COLOURS = [
    ['FlameRed',[.52,.09,.09]],['WhiteDiamond',[.88,.88,.86]],
    ['SilverLeaf',[.55,.56,.57]],['ZirconBlue',[.06,.10,.26]]]


def paint(rgb):
    m = bpy.data.materials['RoverMetroPaint']
    m.diffuse_color = (*rgb,1)
    next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*rgb,1)


def capture(folder, name, direction):
    cam = metro_review.setup()
    target = Vector((0,0,.68))
    cam.location = target + Vector(direction).normalized()*8.3
    cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.scene.render.filepath = os.path.join(folder,'model-'+name+'-final.png')
    bpy.ops.render.render(write_still=True)


def run(folder):
    paint(COLOURS[0][1])
    for name, direction in REFERENCES:
        capture(folder,name,direction)
    for i in range(8):
        a = i*math.pi/4
        capture(folder,'turn-%02d'%i,(math.sin(a),-math.cos(a),.30))
    for name,rgb in COLOURS:
        paint(rgb)
        capture(folder,'colour-'+name,(.72,-1,.30))
    paint(COLOURS[0][1])
