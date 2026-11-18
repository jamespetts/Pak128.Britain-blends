"""Reference-angle diagnostic captures for the Rover 100, not pak sprites."""
import bpy
import os
import math
from mathutils import Vector
import metro_review

REFERENCES = [('r100-1',(.75,-1,.43)), ('r100-2',(.65,-1,.38)),
              ('paula-side',(-1,-.03,.07)), ('paula-rear',(-.65,1,.16))]


def capture(folder, name, direction):
    cam = metro_review.setup()
    target = Vector((0,0,.68))
    cam.location = target + Vector(direction).normalized()*8.3
    cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.scene.render.filepath = os.path.join(folder,'model-'+name+'-final.png')
    bpy.ops.render.render(write_still=True)


def run(folder):
    for name, direction in REFERENCES:
        capture(folder,name,direction)
    for i in range(8):
        a = i*math.pi/4
        capture(folder,'turn-%02d'%i,(math.sin(a),-math.cos(a),.30))
