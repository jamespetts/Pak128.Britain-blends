"""Rover R6 variant of the accepted Metro shell, in metres."""
import bpy
import os
import json
from mathutils import Vector

ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'rover-metro.blend')


def build(cb):
    # Copy scene objects and their data: the source scene remains untouched.
    old = bpy.context.scene
    existing = bpy.data.scenes.get('Rover Metro Stage A')
    if existing:
        for ob in list(existing.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.scenes.remove(existing)
    scene = bpy.data.scenes.new('Rover Metro Stage A')
    scene.unit_settings.system = old.unit_settings.system
    scene.unit_settings.scale_length = 1
    bpy.context.window.scene = scene
    mats = {}
    removed = ('Headlamp', 'Taillamp', 'Grille', 'Slat', 'Indicator',
               'RearIndicator', 'Bumper', 'Plate')
    bounds = []
    for src in old.objects:
        if src.type != 'MESH' or not src.name.startswith('AustinMetroMk2_'):
            continue
        name = src.name.replace('AustinMetroMk2', 'RoverMetro', 1)
        before = cb.world_bbox(src)
        if any(src.name.split('_', 1)[1].startswith(t) for t in removed):
            continue
        ob = src.copy()
        ob.data = src.data.copy()
        ob.name = name
        scene.collection.objects.link(ob)
        for i, mat in enumerate(src.data.materials):
            if mat.name not in mats:
                newname = mat.name.replace('AustinMetroMk2', 'RoverMetro', 1)
                m = bpy.data.materials.get(newname)
                if m is None:
                    m = mat.copy()
                    m.name = newname
                mats[mat.name] = m
            ob.data.materials[i] = mats[mat.name]
        for v in ob.data.vertices:
            v.co.x *= 1.565 / 1.546
            if 'Wheel_R' in ob.name:
                v.co.y -= .001
            if 'Hull' in ob.name and v.co.y < -1.52:
                blend = min(1, (-v.co.y-1.52)/.16127)
                v.co.y += blend * .065 * (abs(v.co.x)/.7825)**3
        bounds.append({'source':src.name, 'copy':name,
                       'source_bounds':before, 'copy_bounds':cb.world_bbox(ob)})
    paint = bpy.data.materials['RoverMetroPaint']
    black = cb.material('RoverMetroBumper', (.018,.018,.018,1))
    dark = cb.material('RoverMetroIntake', (.002,.002,.002,1))
    lamp = cb.material('RoverMetroLamp', (.78,.81,.79,1))
    tail = cb.material('RoverMetroTail', (.55,.012,.008,1))
    amber = cb.material('RoverMetroAmber', (.9,.24,.015,1))
    white = cb.material('RoverMetroPlate', (.9,.9,.86,1))
    yellow = cb.material('RoverMetroRearPlate', (.95,.65,.02,1))

    def panel(name, xz, yfunc, mat, depth=.025):
        front = [(x,yfunc(x),z) for x,z in xz]
        back = [(x,y+depth,z) for x,y,z in front]
        n = len(front)
        faces = [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
        faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        return cb.add_mesh('RoverMetro_'+name,front+back,faces,[mat],[0]*len(faces))

    # Chamfered lamp corners, with the outer end swept into the front wing.
    for sign, tag in ((1,'L'),(-1,'R')):
        outline = [(.405,.674),(.697,.674),(.721,.697),(.692,.828),
                   (.662,.850),(.470,.850),(.435,.832)]
        panel('Headlamp_'+tag,[(sign*x,z) for x,z in outline],
              lambda x:-1.690+.065*(abs(x)/.7825)**3,lamp)
        outline = [(.666,.680),(.723,.692),(.701,.821),(.681,.838)]
        panel('Indicator_'+tag,[(sign*x,z) for x,z in outline],
              lambda x:-1.695+.065*(abs(x)/.7825)**3,lamp)
        outline = [(.469,.641),(.696,.641),(.712,.663),(.700,.811),
                   (.670,.836),(.490,.836),(.469,.812)]
        panel('Taillamp_'+tag,[(sign*x,z) for x,z in outline],
              lambda x:1.696-.003*(abs(x)/.7825)**3,tail,-.035)
        panel('RearIndicator_'+tag,
              [(sign*x,z) for x,z in [(.538,.648),(.699,.648),(.699,.710),(.550,.710)]],
              lambda x:1.701-.003*(abs(x)/.7825)**3,amber,-.018)
        panel('RearReverse_'+tag,
              [(sign*x,z) for x,z in [(.478,.648),(.533,.648),(.540,.682),(.478,.682)]],
              lambda x:1.701-.003*(abs(x)/.7825)**3,white,-.018)

    # Bumpers wrap the corners in plan; shallow rounded outline, not square boxes.
    for front, tag in ((True,'F'),(False,'R')):
        sign = -1 if front else 1
        xs = [-.789,-.779,-.690,0,.690,.779,.789]
        ys = [1.490,1.650,1.693,1.693,1.693,1.650,1.490]
        vv = []
        for z in (.335,.355,.598,.637):
            inset = .003 if z in (.335,.637) else 0
            vv += [(x*(1-inset),sign*(y-inset),z) for x,y in zip(xs,ys)]
        ff = []
        for j in range(3):
            for i in range(6):
                a=j*7+i
                ff.append((a,a+1,a+8,a+7))
        # Inner closure sits inside the original shell.
        vv += [(x,sign*1.46,z) for z in (.335,.637) for x in (-.769,.769)]
        ff += [(0,6,29,28),(21,30,31,27),(0,28,30,21),
               (6,27,31,29),(28,29,31,30)]
        cb.add_mesh('RoverMetro_Bumper_'+tag,vv,ff,[black],[0]*len(ff))
    panel('Intake', [(-.385,.554),(.385,.554),(.407,.575),(.407,.615),
                    (.380,.627),(-.380,.627),(-.407,.615),(-.407,.575)],
          lambda x:-1.701+.003*(abs(x)/.407)**2,dark,.025)
    cb.add_boxes('RoverMetro_Plate_F',[((0,-1.695,.465,.450,.016,.110),0)],[white])
    cb.add_boxes('RoverMetro_Plate_R',[((0,1.695,.747,.450,.016,.110),0)],[yellow])
    cb.add_boxes('RoverMetro_HatchHandle',[((0,1.690,.827,.51,.023,.029),0)],[black])
    cb.add_boxes('RoverMetro_Badge',[((0,-1.690,.764,.033,.016,.046),0)],[black])
    # The diagnostic save contains only the copied scene and its dependencies.
    with open(os.path.join(ROOT,'../../ai/temp/rover-metro-copy-bounds.json'),'w') as f:
        json.dump(bounds,f,indent=2)
    bpy.data.libraries.write(MASTER,{scene},fake_user=True)
    print('SAVED',MASTER,'scene objects',len(scene.objects))
    return scene
