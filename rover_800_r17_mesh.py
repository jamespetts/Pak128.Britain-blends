"""R17 fastback variant of the corrected XX metres master."""
import bpy
import os
import json
import math
from mathutils import Vector
import car_builder as cb

P = 'Rover800R17'

def build(root):
    scene=bpy.data.scenes.get(P+'StageA')
    if scene:
        for ob in list(scene.objects):
            bpy.data.objects.remove(ob,do_unlink=True)
    else:
        scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    source=bpy.data.scenes.get('Rover800XXStageA')
    if source is None:
        with bpy.data.libraries.load(os.path.join(root,'citycars/4.5/rover-800-xx.blend')) as (a,b):
            b.scenes=['Rover800XXStageA']
        source=b.scenes[0]
    assert source.objects.get('Rover800XX_Roof') is not None
    mats={}
    for old in source.objects:
        if old.type!='MESH':
            continue
        ob=old.copy()
        ob.data=old.data.copy()
        before=cb.world_bbox(old)
        ob.name=old.name.replace('Rover800XX',P)
        scene.collection.objects.link(ob)
        print('COPY_BOUNDS',old.name,before,ob.name,cb.world_bbox(ob))
        for i,mat in enumerate(ob.data.materials):
            if mat.name not in mats:
                name=mat.name.replace('Rover800XX',P)
                target=bpy.data.materials.get(name)
                if target is None:
                    target=mat.copy()
                    target.name=name
                mats[mat.name]=target
            ob.data.materials[i]=mats[mat.name]
        for v in ob.data.vertices:
            y=v.co.y
            if abs(y)>1.75 and '_Wheel_' not in old.name:
                v.co.y+=math.copysign(.094*(abs(y)-1.75)/(.597),y)
            if v.co.z>.60:
                v.co.z-=.035*(v.co.z-.60)/(.798)
            if old.name.endswith('_Hull') and y < -1.05 and v.co.z>.65:
                v.co.z+=.075*min(1,(-y-1.05)/1.275)
            if old.name.endswith('_Hull') and abs(y)>2.15 and v.co.z<.65:
                v.co.y-=math.copysign(.065*min(1,(abs(y)-2.15)/.175),y)
    paint=bpy.data.materials[P+'Paint']
    paint.diffuse_color=(.42,.05,.07,1)
    next(n for n in paint.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.42,.05,.07,1)
    glass=bpy.data.materials[P+'Glass']
    glass.diffuse_color=(0,0,0,1)
    next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(0,0,0,1)
    dark=bpy.data.materials[P+'Rubber']
    chrome=cb.material(P+'Chrome',(.67,.68,.67,1),metallic=.7)
    lamp=bpy.data.materials[P+'Lamp']
    red=bpy.data.materials[P+'Tail']
    amber=bpy.data.materials[P+'Amber']
    def remove(tags):
        for ob in list(scene.objects):
            if any(t in ob.name for t in tags):
                bpy.data.objects.remove(ob,do_unlink=True)
    remove(['Headlamp','FrontWrapLamp','Taillamp','TailWrapLamp','TailIndicator','Grille','Bumper','Plate','Spoiler'])
    def box(n,c,d,m):
        return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])
    def panel(n,outline,y,depth,m):
        count=len(outline)
        verts=[(x,yy,z) for yy in (y,y+depth) for x,z in outline]
        faces=[tuple(range(count-1,-1,-1)),tuple(range(count,2*count))]
        faces += [(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
        return cb.add_mesh(P+'_'+n,verts,faces,[m],[0]*len(faces))
    def rounded(n,x,z,w,h,y,d,m,r=.025):
        pts=[(x-w/2+r,z-h/2),(x+w/2-r,z-h/2),(x+w/2,z-h/2+r),
             (x+w/2,z+h/2-r),(x+w/2-r,z+h/2),(x-w/2+r,z+h/2),
             (x-w/2,z+h/2-r),(x-w/2,z-h/2+r)]
        return panel(n,pts,y,d,m)
    rounded('GrilleSurround',0,.780,.642,.225,-2.409,.055,chrome)
    rounded('GrilleInset',0,.780,.600,.187,-2.417,.025,dark,.020)
    for i in range(-13,14):
        x=i*.020
        box('GrilleBar_%02d'%(i+13),(x,-2.425,.780),(.006,.015,.170),chrome)
    box('GrilleCentre',(0,-2.431,.780),(.018,.016,.184),chrome)
    for side,sign in [('L',1),('R',-1)]:
        rounded('Headlamp_'+side,sign*.535,.768,.395,.167,-2.417,.055,lamp,.028)
        panel('OuterLamp_'+side,[(sign*.742,.689),(sign*.827,.706),
              (sign*.805,.826),(sign*.742,.850)],-2.395,.095,lamp)
        rounded('TailLamp_'+side,sign*.535,.766,.505,.226,2.418,-.055,red,.038)
        rounded('TailIndicator_'+side,sign*.590,.823,.370,.083,2.425,-.020,amber,.020)
        rounded('ReverseLamp_'+side,sign*.335,.823,.100,.083,2.432,-.020,lamp,.009)
        box('TailWrap_'+side,(sign*.802,2.268,.769),(.031,.245,.192),red)
        rounded('FogLamp_'+side,sign*.600,.409,.170,.073,-2.434,.035,lamp,.022)
    for end,sign in [('F',-1),('R',1)]:
        rounded('Bumper_'+end,0,.478,1.630,.264,sign*2.429,-sign*.115,paint,.070)
        rounded('BumperInsert_'+end,0,.563,1.637,.065,sign*2.435,-sign*.030,dark,.020)
        box('BumperChrome_'+end,(0,sign*2.438,.594),(1.590,.012,.014),chrome)
        rounded('Plate_'+end,0,.480 if sign<0 else .787,.390,.105,sign*2.441,-sign*.023,bpy.data.materials[P+'Plate'],.008)
    rounded('LowerIntake',0,.372,.820,.080,-2.438,.030,dark,.025)
    for ob in scene.objects:
        if ob.type=='MESH':
            for v in ob.data.vertices:
                v.co.y=max(-2.441,min(2.441,v.co.y))
                if abs(v.co.y)>2.30 and abs(v.co.x)>.70:
                    v.co.y-=math.copysign(.075*min(1,(abs(v.co.x)-.70)/.15),v.co.y)
    scene.unit_settings.scale_length=1
    bpy.context.view_layer.update()
    assert abs(max(v.co.z for v in scene.objects[P+'_Roof'].data.vertices)-1.363)<1e-5
    path=os.path.join(root,'citycars/4.5/rover-800-r17.blend')
    with open(os.path.join(root,'citycars/rover-800-r17-colours.json'),'w') as f:
        json.dump([['red',[.42,.05,.07]],['grey',[.18,.18,.19]],['white',[.83,.82,.74]],['blue',[.12,.19,.34]]],f,indent=2)
    bpy.ops.wm.save_as_mainfile(filepath=path)

def export(root,report):
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    with open(report,'w') as f:
        json.dump({'count':len(obs),'objects':[{'name':o.name,'world_bounds_m':cb.world_bbox(o)} for o in obs]},f,indent=2)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    original={o.name:[v.co.copy() for v in o.data.vertices] for o in obs}
    try:
        for o in obs:
            for v in o.data.vertices:
                v.co.x*=cb.FX
                v.co.y*=cb.FY
                v.co.z*=cb.FZ
            o.select_set(True)
        bpy.context.view_layer.objects.active=obs[0]
        bpy.context.view_layer.update()
        bpy.ops.wm.collada_export(filepath=os.path.join(root,'citycars/4.5/rover-800-r17.dae'),selected=True,check_existing=False)
    finally:
        for o in obs:
            for v,co in zip(o.data.vertices,original[o.name]):
                v.co=co
        bpy.context.view_layer.update()
    print('METRES_RESTORED',len(obs),cb.world_bbox(bpy.context.scene.objects[P+'_Roof']))

def capture(folder,stem,direction):
    import rover_800_xx_mesh as xx
    old=xx.P
    xx.P=P
    try:
        xx.capture(folder,stem,direction)
    finally:
        xx.P=old
