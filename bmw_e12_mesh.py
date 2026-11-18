"""BMW E12: new photograph-derived shell, real metres, front -Y."""
import bpy
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT=os.path.dirname(__file__)
P='BMW5E12'
MASTER=os.path.join(ROOT,'citycars','4.5','bmw-e12.blend')
DAE=MASTER[:-6]+'.dae'
REF=os.path.join(ROOT,'citycars','references','bmw-e12')
# Side photograph: bumper ends 115/1486, axles 348/1125,
# roof leading/trailing corners about 638/1050; cowl about 477.
# Published dimensions calibrate the perspective-affected measurements.
BODY=[(-2.25,.770,.855),(-2.17,.812,.895),(-1.51,.845,.935),
      (-1.10,.845,.955),(-.10,.845,.965),(1.126,.840,.980),
      (1.60,.831,.980),(2.16,.805,.935),(2.25,.775,.880)]
ROOF=[(-1.10,.967,.787),(-.60,1.385,.690),(-.48,1.400,.680),
      (.72,1.400,.680),(.88,1.375,.695),(1.44,.980,.787)]

def setup():
    h.P=P

def mesh(n,v,f,m):
    setup()
    return h.mesh(n,v,f,m)

def box(n,c,d,m):
    setup()
    return h.box(n,c,d,m)

def tube(n,p,r,m):
    setup()
    return h.tube(n,p,r,m)

def panel(n,p,m,normal):
    setup()
    return h.panel(n,p,m,normal)

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def loft(n,rows,m):
    k=len(rows[0])
    v=[p for row in rows for p in row]
    f=[tuple(range(k-1,-1,-1)),tuple((len(rows)-1)*k+j for j in range(k))]
    for i in range(len(rows)-1):
        f.extend([(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k) for j in range(k)])
    return mesh(n,v,f,m)

def build_shell():
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    for n,c in [('Paint',(.55,.55,.55)),('Glass',(0,0,0)),('Rubber',(.018,.018,.018)),
                ('Chrome',(.65,.65,.65)),('Lamp',(.92,.91,.83)),('Tail',(.65,.008,.008)),
                ('Amber',(.95,.27,.008)),('Plate',(.85,.85,.80))]:
        cb.material(P+n,(*c,1),roughness=.65)
    paint=bpy.data.materials[P+'Paint']
    ys=sorted(set([r[0] for r in BODY]+[cy+.335*math.cos(i*math.pi/24)
              for cy in (-1.51,1.126) for i in range(25)]))
    rows=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        low=.245
        for cy in (-1.51,1.126):
            d=abs(y-cy)
            if d<.335:
                low=max(low,.315+math.sqrt(.335**2-d*d))
        rows.append([(-w*.97,y,low),(-w,y,max(low+.008,.40)),
                     (-w,y,max(low+.018,z-.13)),(-w*.94,y,z),
                     (0,y,z+.015),(w*.94,y,z),
                     (w,y,max(low+.018,z-.13)),(w,y,max(low+.008,.40)),
                     (w*.97,y,low)])
    loft('Hull',rows,paint)
    loft('Cabin',[[(-.787,y,.950),(-w,y,z),(0,y,z+.025),
                   (w,y,z),(.787,y,.950)] for y,z,w in ROOF],paint)
    save()

def side(y,z,s):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=(z-.950)/(top-.950)
    return (s*(.787+(w-.787)*t),y,z)

def glazing():
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-1.055,-.635,(0,-.64,.77)),
                              ('RearScreen',.925,1.385,(0,.58,.81))]:
        rows=[]
        for y in [y0,y1]:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            rows.append([(x,y,z+.025*(1-abs(x)/w)) for x in [-w+.045,0,w-.045]])
        # Each half follows the roof crown; one closed object per complete screen.
        n=Vector(normal).normalized()
        v=[tuple(Vector(p)+n*.015) for row in rows for p in row]
        v+= [tuple(Vector(p)-n*.030) for p in v]
        f=[(0,1,4,3),(1,2,5,4),(9,10,7,6),(10,11,8,7)]
        rim=[0,1,2,5,4,3]
        f += [(a,b,b+6,a+6) for a,b in zip(rim,rim[1:]+rim[:1])]
        mesh(name,v,f,glass)
    for tag,s in [('L',1),('R',-1)]:
        for name,yz in [
          ('FrontDoorGlass',[(-1.015,.994),(-.565,1.351),(-.48,1.359),(-.08,1.359),(-.08,.994)]),
          ('RearDoorGlass',[(.005,.994),(.005,1.359),(.54,1.359),(.54,.994)]),
          ('QuarterGlass',[(.58,.994),(.58,1.359),(.665,1.359),(.86,1.19),(.92,1.035),(.855,.994)])]:
            panel(name+'_'+tag,[side(y,z,s) for y,z in yz],glass,(s,0,.24))
    save()

def disk(n,x,y,z,r,m):
    pts=[(x+r*math.cos(i*math.tau/16),y,z+r*math.sin(i*math.tau/16)) for i in range(16)]
    return panel(n,pts,m,(0,-1,0))

def details():
    dark,chrome,lamp,red,amber,plate=[bpy.data.materials[P+n] for n in
                                      ['Rubber','Chrome','Lamp','Tail','Amber','Plate']]
    for tag,s in [('L',1),('R',-1)]:
        for ax,y in [('F',-1.51),('R',1.126)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,s*.800,y,.315,.315,.185,[dark,chrome])
        for j,ys in enumerate([[-2.13,-1.83],[-1.18,0,.79],[1.46,1.80,2.12]]):
            tube('SideMoulding_'+tag+str(j),[(s*(h.interp(BODY,y,1)+.002),y,.510) for y in ys],.014,chrome)
        for j,y in enumerate([-.20,.73]):
            box('Handle_'+tag+str(j),(s*.843,y,.87),(.025,.17,.037),chrome)
            tube('DoorSeam_'+tag+str(j),[(s*.799,y+.13,.960),(s*.848,y+.13,.70),(s*.824,y+.13,.27)],.003,dark)
        panel('CpillarVent_'+tag,[side(y,z,s) for y,z in [(1.005,1.005),(1.33,1.005),(1.22,1.085),(1.04,1.085)]],dark,(s,0,.2))
        box('Mirror_'+tag,(s*.845,-.90,1.035),(.11,.17,.095),chrome)
        for j,x in enumerate([.425,.660]):
            disk('LampRim_'+tag+str(j),s*x,-2.263,.757,.108,chrome)
            disk('Headlamp_'+tag+str(j),s*x,-2.282,.757,.094,lamp)
        box('TailChrome_'+tag,(s*.565,2.250,.739),(.440,.045,.209),chrome)
        box('Taillamp_'+tag,(s*.565,2.277,.739),(.410,.025,.181),red)
        box('TailIndicator_'+tag,(s*.718,2.293,.739),(.085,.018,.165),amber)
        box('ReverseLamp_'+tag,(s*.535,2.294,.728),(.09,.020,.060),lamp)
        box('FrontIndicator_'+tag,(s*.65,-2.284,.478),(.22,.035,.066),amber)
    box('Grille',(0,-2.253,.757),(1.53,.060,.235),dark)
    for tag,s in [('L',1),('R',-1)]:
        box('KidneyRim_'+tag,(s*.086,-2.289,.753),(.160,.032,.260),chrome)
        box('Kidney_'+tag,(s*.086,-2.309,.753),(.126,.018,.226),dark)
    for tag,s in [('F',-1),('R',1)]:
        tube('Bumper_'+tag,[(-.810,s*1.98,.548),(-.80,s*2.20,.548),
                            (-.70,s*2.278,.548),(.70,s*2.278,.548),
                            (.80,s*2.20,.548),(.810,s*1.98,.548)],.032,chrome)
        box('BumperRubber_'+tag,(0,s*2.298,.535),(1.43,.024,.035),dark)
        box('Plate_'+tag,(0,s*2.291,.65 if s==1 else .438),(.40,.022,.115),plate)
    # Fit only the extremities to the published bumper-to-bumper length.
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            for v in o.data.vertices:
                if v.co.y < -2.25:
                    v.co.y=-2.25+(v.co.y+2.25)*(.060/.068)
    save()

def export():
    # Isolated export scene: do not include the untouched default scene's cube.
    bpy.ops.object.select_all(action='DESELECT')
    objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    for o in objs:
        o.select_set(True)
        for v in o.data.vertices:
            v.co.x*=cb.FX
            v.co.y*=cb.FY
            v.co.z*=cb.FZ
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.wm.collada_export(filepath=DAE,selected=True,check_existing=False)
    print('EXPORTED',len(objs),os.path.getsize(DAE))
    bpy.ops.wm.open_mainfile(filepath=MASTER)

def capture(stem,direction):
    scene=bpy.context.scene
    try:
        scene.render.engine='BLENDER_WORKBENCH'
    except TypeError as e:
        raise RuntimeError(str(e))
    sh=scene.display.shading
    for prop,want in [('light','STUDIO'),('color_type','MATERIAL'),('background_type','WORLD')]:
        vals=[i.identifier for i in sh.bl_rna.properties[prop].enum_items]
        setattr(sh,prop,next(v for v in vals if v==want))
    if scene.world is None:
        scene.world=bpy.data.worlds.new(P+'ReviewWorld')
    scene.world.color=(.18,.18,.18)
    scene.render.resolution_x=900
    scene.render.resolution_y=500
    scene.render.resolution_percentage=100
    cam=bpy.data.objects.get(P+'_ReviewCamera')
    if cam is None:
        cam=bpy.data.objects.new(P+'_ReviewCamera',bpy.data.cameras.new(P+'_ReviewCamera'))
        scene.collection.objects.link(cam)
    cam.location=Vector((0,0,.72))+Vector(direction).normalized()*10
    cam.rotation_euler=(Vector((0,0,.72))-cam.location).to_track_quat('-Z','Y').to_euler()
    vals=[i.identifier for i in cam.data.bl_rna.properties['type'].enum_items]
    cam.data.type=next(v for v in vals if v=='ORTHO')
    cam.data.ortho_scale=5.2
    scene.camera=cam
    scene.render.filepath=os.path.join(REF,stem+'.png')
    bpy.ops.render.render(write_still=True)

def bounds():
    rows={o.name:cb.world_bbox(o) for o in bpy.context.scene.objects if o.type=='MESH'}
    print(json.dumps(rows,indent=2))
    return rows
