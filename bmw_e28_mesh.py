"""BMW E28 Stage A. New profiles measured from bmw-e28-1..4 photographs.

Calibration supplied by orchestrator: Wikipedia BMW 5 Series (E28),
4.620 x 1.700 x 1.415 m; wheelbase 2.625 m. Perspective photo measurements
are approximate, not an alternative dimensional specification.
"""
import os
import math
import json
import bpy
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT = os.path.dirname(__file__)
P = 'BMW5E28'
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'bmw-e28.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'bmw-e28')
BODY = [(-2.245,.775,.875),(-2.17,.815,.880),(-1.80,.840,.889),
        (-1.48,.850,.895),(-1.12,.850,.923),(0,.850,.938),
        (1.15,.850,.950),(1.46,.839,.943),(2.12,.815,.905),
        (2.245,.780,.825)]
ROOF = [(-1.15,.940,.782),(-.72,1.300,.696),(-.60,1.375,.682),
        (-.35,1.390,.680),(.48,1.390,.680),(.68,1.365,.690),
        (1.25,.965,.790)]

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF
    h.BODY=BODY
    h.ROOF=ROOF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def loft(name,rings,mat):
    n=len(rings[0])
    verts=[p for r in rings for p in r]
    faces=[tuple(range(n-1,-1,-1)),
           tuple((len(rings)-1)*n+j for j in range(n))]
    for i in range(len(rings)-1):
        faces.extend([(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n)
                      for j in range(n)])
    return h.mesh(name,verts,faces,mat)

def build_shell():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral master placeholder only; colourways are supplied at Stage B.
    paint=cb.material(P+'Paint',(.5,.5,.5,1))
    glass=cb.material(P+'Glass',(0,0,0,1))
    rubber=cb.material(P+'Rubber',(.018,.018,.018,1))
    chrome=cb.material(P+'Chrome',(.60,.60,.60,1))
    cb.material(P+'Lamp',(.9,.9,.85,1))
    cb.material(P+'Tail',(.65,.012,.015,1))
    cb.material(P+'Amber',(.95,.28,.008,1))
    cb.material(P+'Plate',(.85,.85,.85,1))
    ys=sorted(set([r[0] for r in BODY]+[cy+.345*math.cos(i*math.pi/24)
                   for cy in (-1.48,1.145) for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.245
        for cy in (-1.48,1.145):
            d=abs(y-cy)
            if d<.345:
                under=max(under,.310+math.sqrt(max(0,.345**2-d*d)))
        rings.append([(-w*.96,y,under),(-w,y,max(under+.008,.43)),
                      (-w,y,max(under+.016,z-.10)),(-w*.965,y,z),
                      (0,y,z+.015),(w*.965,y,z),
                      (w,y,max(under+.016,z-.10)),(w,y,max(under+.008,.43)),
                      (w*.96,y,under)])
    loft('Hull',rings,paint)
    loft('Cabin',[[(-.79,y,.928),(-w,y,z),(0,y,z+.025),(w,y,z),(.79,y,.928)]
                  for y,z,w in ROOF],paint)
    for tag,cy,sg in [('FL',-1.48,1),('FR',-1.48,-1),
                      ('RL',1.145,1),('RR',1.145,-1)]:
        cb.build_wheel(P+'_Wheel_'+tag,sg*.805,cy,.310,.310,.185,[rubber,chrome])
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=max(0,min(1,(z-.928)/max(.001,top-.928)))
    return (sg*(.790*(1-t)+w*t),y,z)

def details():
    configure()
    paint,glass,dark,chrome,lamp,red,amber,plate=[bpy.data.materials[P+s] for s in
        ['Paint','Glass','Rubber','Chrome','Lamp','Tail','Amber','Plate']]
    for name,y0,y1,n in [('Windscreen',-1.102,-.633,(0,-.67,.74)),
                          ('RearScreen',.714,1.205,(0,.60,.80))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        pts=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            pts.append([Vector((x,y,z+.025*(1-abs(x)/w))) for x in [-w+.035,0,w-.035]])
        # Separate closed strips preserve every sampled crown boundary.
        verts=[tuple(p+Vector(n).normalized()*.015) for row in pts for p in row]
        k=len(verts)
        verts += [tuple(Vector(p)-Vector(n).normalized()*.030) for p in verts]
        faces=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                faces += [q,tuple(a+k for a in reversed(q))]
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        faces += [(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])]
        h.mesh(name,verts,faces,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontDoorGlass',[(-1.055,.965),(-.682,1.282),(-.566,1.343),(-.095,1.349),(-.13,.965)]),
            ('RearDoorGlass',[(-.065,.965),(-.030,1.349),(.475,1.348),(.505,.965)]),
            ('QuarterGlass',[(.555,.965),(.525,1.343),(.635,1.322),(.966,1.083),(.995,1.035),(.905,.965)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.24))
        h.tube('WaistTrim_'+tag,[(sg*.852,y,.535) for y in [-1.08,0,.76]],.024,dark)
        h.tube('WaistChrome_'+tag,[(sg*.853,y,.563) for y in [-1.08,0,.76]],.006,chrome)
        for num,y in enumerate([-.23,.64]):
            h.box('Handle%d_'%num+tag,(sg*.839,y,.852),(.025,.155,.038),dark)
        h.tube('DoorSeam_'+tag,[(sg*.845,-.1,.925),(sg*.852,-.1,.57),(sg*.826,-.1,.26)],.003,dark)
        h.box('Mirror_'+tag,(sg*.852,-.955,1.012),(.17,.14,.12),dark)
    # Broad black front panel and four circular lamps, outer pair larger.
    h.box('Grille',(0,-2.250,.737),(1.49,.035,.238),dark)
    for sg,tag in [(1,'L'),(-1,'R')]:
        for j,x,r in [(0,.626,.104),(1,.397,.088)]:
            pts=[(sg*x+r*math.cos(i*math.tau/20),-2.272,.738+r*math.sin(i*math.tau/20)) for i in range(20)]
            h.panel('Headlamp%d_'%j+tag,pts,lamp,(0,-1,0),.012,.030)
        h.box('KidneyChrome_'+tag,(sg*.094,-2.279,.739),(.166,.030,.235),chrome)
        h.box('KidneyBlack_'+tag,(sg*.094,-2.298,.739),(.132,.024,.201),dark)
        h.box('Indicator_F_'+tag,(sg*.615,-2.245,.426),(.270,.045,.095),amber)
        # Three horizontal bands on each rear lamp cluster.
        for name,z,m in [('Taillamp',.670,red),('RearWhite',.739,lamp),('RearAmber',.800,amber)]:
            h.box(name+'_'+tag,(sg*.545,2.246,z),(.465,.038,.059),m)
    for tag,sg in [('F',-1),('R',1)]:
        h.box('Bumper_'+tag,(0,sg*2.255,.535),(1.64,.110,.115),dark)
        h.box('BumperChrome_'+tag,(0,sg*2.258,.596),(1.63,.098,.022),chrome)
        for s in [-1,1]:
            h.box('BumperReturn_'+tag+str(s),(s*.812,sg*2.10,.535),(.047,.31,.112),dark)
        h.box('Plate_'+tag,(0,-2.307 if sg<0 else 2.252,.534 if sg<0 else .738),(.40,.018,.105),plate)
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg=-1 if v.co.y<0 else 1
            if abs(v.co.y)>2.15:
                v.co.y=sg*(2.15+(abs(v.co.y)-2.15)*(.160)/(ends[sg]-2.15))
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=5.4,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def bounds():
    rows=[{'name':o.name,'bounds_metres':cb.world_bbox(o)}
          for o in bpy.context.scene.objects if o.type=='MESH']
    path=os.path.join(REF,'bmw-e28-bounds.json')
    with open(path,'w') as f:
        json.dump(rows,f,indent=2)
    print(json.dumps(rows))
