"""Jaguar 420 front-end variant; preserves the source S-Type scene and meshes."""
import bpy
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import jaguar_s_type_1963_mesh as source

P = 'Jaguar420'
SLUG = 'jaguar-420'


def build(root):
    scene = bpy.data.scenes.get(P+'StageA')
    if scene:
        bpy.context.window.scene = bpy.data.scenes['JaguarSTypeStageA']
        bpy.data.scenes.remove(scene)
    for ob in list(bpy.data.objects):
        if ob.name.startswith(P+'_'):
            bpy.data.objects.remove(ob, do_unlink=True)
    scene = bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene = scene
    source.enum_set(scene.unit_settings, 'system', 'METRIC')
    scene.unit_settings.scale_length = 1
    mats = {}
    for ob in bpy.data.scenes['JaguarSTypeStageA'].objects:
        if ob.type != 'MESH':
            continue
        before = cb.world_bbox(ob)
        cp = ob.copy()
        cp.data = ob.data.copy()
        cp.name = ob.name.replace('JaguarSType', P, 1)
        scene.collection.objects.link(cp)
        for slot in cp.material_slots:
            old = slot.material
            if old.name not in mats:
                name = old.name.replace('JaguarSType', P, 1)
                new = bpy.data.materials.get(name)
                if new is None:
                    new = old.copy()
                    new.name = name
                mats[old.name] = new
            slot.material = mats[old.name]
        print('COPY_BOUNDS', ob.name, before, cp.name, cb.world_bbox(cp))
    paint = bpy.data.materials[P+'Paint']
    chrome = bpy.data.materials[P+'Chrome']
    dark = bpy.data.materials[P+'Rubber']
    light = bpy.data.materials[P+'Lamp']
    amber = bpy.data.materials[P+'Amber']
    remove = ('Headlamp', 'InboardLamp', 'Grille', 'Indicator_', 'BonnetCentre')
    for ob in list(scene.objects):
        n = ob.name[len(P)+1:]
        if any(n.startswith(s) for s in remove):
            bpy.data.objects.remove(ob, do_unlink=True)
    hull = bpy.data.objects[P+'_Hull']
    for v in hull.data.vertices:
        y = v.co.y
        if y < -.94:
            t = min(1, (-y-.94)/1.36)
            v.co.x *= 1 + .0113*t + .16*t**6
            v.co.y -= .012*t
            if v.co.z > .70:
                v.co.z += .025*t
    for ob in scene.objects:
        if ob == hull:
            continue
        for v in ob.data.vertices:
            if v.co.y < -1.0 and not any(s in ob.name for s in ('Wheel','WireRim','Spoke','Spinner')):
                v.co.y -= .012*min(1,(-v.co.y-1)/1.3)
    def mesh(n, v, f, m):
        return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))
    def tube(n, pts, r, m):
        v = []
        for i,p in enumerate(pts):
            t = (Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
            a = t.cross(Vector((0,0,1)))
            if a.length < .01:
                a = t.cross(Vector((0,1,0)))
            a.normalize()
            b = t.cross(a).normalized()
            v.extend([tuple(Vector(p)+r*(a*math.cos(j*math.tau/8)+b*math.sin(j*math.tau/8))) for j in range(8)])
        f = [tuple(range(7,-1,-1))]
        for i in range(len(pts)-1):
            f.extend([(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for j in range(8)])
        f.append(tuple((len(pts)-1)*8+j for j in range(8)))
        return mesh(n,v,f,m)
    def panel(n, pts, m):
        k=len(pts)
        return mesh(n,pts+[(x,y+.06,z) for x,y,z in pts],
                    [tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)
    def oval(n,x,y,z,r,m):
        return panel(n,[(x+r*math.cos(i*math.tau/40),y,z+r*math.sin(i*math.tau/40)) for i in range(40)],m)
    for tag, sign in [('L',1),('R',-1)]:
        for typ,x,z,r in [('Outer',.655,.832,.115),('Inner',.401,.795,.100)]:
            # Closed nacelles merge rearward into the wider bonnet and wings.
            rings=[(-2.310,r+.018,z),(-2.20,r+.041,z-.005),(-1.97,r+.055,.817),(-1.63,r+.040,.830)]
            v=[]; f=[]
            for y,rr,zz in rings:
                v.extend([(sign*x+rr*math.cos(i*math.tau/32),y,zz+rr*math.sin(i*math.tau/32)) for i in range(32)])
            for k in range(3):
                f.extend([(k*32+i,k*32+(i+1)%32,(k+1)*32+(i+1)%32,(k+1)*32+i) for i in range(32)])
            f += [tuple(range(31,-1,-1)),tuple(96+i for i in range(32))]
            mesh(typ+'Wing_'+tag,v,f,paint)
            oval(typ+'LampRim_'+tag,sign*x,-2.324,z,r+.010,chrome)
            oval(typ+'Lamp_'+tag,sign*x,-2.331,z,r,light)
        oval('Indicator_'+tag,sign*.709,-2.303,.535,.043,amber)
    # Rounded rectangular grille, wider and lower than the S-Type oval.
    outline=[]
    for i in range(64):
        a=i*math.tau/64
        x=.286*math.copysign(abs(math.cos(a))**.35,math.cos(a))
        z=.710+.242*math.copysign(abs(math.sin(a))**.42,math.sin(a))
        outline.append((x,-2.342,z))
    panel('Grille',outline,dark)
    tube('GrilleChrome',outline+[outline[0]],.017,chrome)
    for i in range(-14,15):
        x=i*.018
        h=.228*(1-(abs(x)/.282)**5)**.24
        tube('GrilleBar_%02d'%(i+14),[(x,-2.358,.710-h),(x,-2.358,.710+h)],.004,chrome)
    tube('GrilleDivider',[(0,-2.366,.470),(0,-2.366,.954)],.012,chrome)
    tube('BonnetCentre',[(0,-2.25,.974),(0,-1.74,1.057),(0,-.95,1.043)],.005,chrome)
    bpy.context.view_layer.update()
    with open(os.path.join(root,'citycars',SLUG+'-colours.json'),'w') as f:
        json.dump([['BritishRacingGreen',[.03,.10,.06]],['CarmenRed',[.55,.03,.04]],['OldEnglishWhite',[.84,.84,.80]],['OpalescentSilver',[.45,.46,.47]]],f,indent=2)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'citycars','4.5',SLUG+'.blend'))
    print('SAVED',SLUG,len([o for o in scene.objects if o.type=='MESH']))


def export(root, report):
    old=source.SLUG
    source.SLUG=SLUG
    try:
        source.export(root, report)
    finally:
        source.SLUG=old


def capture(folder, stem, direction, perspective=True):
    old=source.P
    source.P=P
    try:
        source.capture(folder,stem,direction,perspective=perspective)
    finally:
        source.P=old
