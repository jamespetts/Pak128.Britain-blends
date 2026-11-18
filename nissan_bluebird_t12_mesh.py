"""T12 saloon, photograph pack 1-4; Stage A metres, front -Y.

Calibration supplied by commissioning session: engineindetail T12/T72 and
Wikipedia Nissan Violet T12: 4.400 x 1.690 x 1.395, wheelbase 2.550 m.
Photo 1 approximate axle separation / bumper length: 715/1245=.574.
Photo-derived cowl, roof leading edge, roof trailing edge, rear-screen base
positions approximately .37, .49, .74, .85 of visible bumper length.
Neutral inspection paint is not a production colourway.
"""
import bpy
import os
import math
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P='NissanBluebirdT12'
ROOT=os.path.dirname(__file__)
MASTER=os.path.join(ROOT,'citycars','4.5','nissan-bluebird-t12.blend')
REF=os.path.join(ROOT,'citycars','references','nissan-bluebird-t12')
BODY=[(-2.17,.770,.820),(-2.06,.811,.850),(-1.72,.837,.880),
      (-1.15,.845,.912),(-.58,.845,.932),(.30,.845,.940),
      (1.40,.840,.949),(1.70,.825,.945),(2.17,.782,.912)]
ROOF=[(-.580,.938,.787),(-.04,1.350,.692),(.12,1.370,.690),
      (.85,1.370,.690),(1.16,1.350,.697),(1.65,.950,.787)]
BASE=.930

def configure():
    h.P,h.MASTER,h.REF,h.BODY,h.ROOF=P,MASTER,REF,BODY,ROOF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def loft(name,rings,mat):
    n=len(rings[0]); v=[p for r in rings for p in r]
    f=[tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+j for j in range(n))]
    for i in range(len(rings)-1):
        f.extend([(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for j in range(n)])
    return h.mesh(name,v,f,mat)

def build():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    for name,rgb in [('Paint',(.55,.55,.55)),('Glass',(0,0,0)),
                     ('Rubber',(.022,.022,.022)),('Chrome',(.65,.65,.65)),
                     ('Hub',(.48,.48,.48)),('Lamp',(.90,.90,.86)),
                     ('Tail',(.65,.008,.015)),('Amber',(.75,.19,.015)),
                     ('Plate',(.88,.88,.84))]:
        cb.material(P+name,(*rgb,1),roughness=.7)
    paint=bpy.data.materials[P+'Paint']
    ys=sorted(set([r[0] for r in BODY]+[cy+.310*math.cos(i*math.pi/24)
                for cy in (-1.15,1.40) for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.225
        for cy in (-1.15,1.40):
            d=abs(y-cy)
            if d<.310:
                under=max(under,.290+math.sqrt(max(0,.310**2-d*d)))
        rings.append([(-w*.97,y,under),(-w,y,max(.36,under+.012)),
                      (-w*.995,y,max(under+.024,z-.10)),(-w*.95,y,z),
                      (0,y,z+.015),(w*.95,y,z),(w*.995,y,max(under+.024,z-.10)),
                      (w,y,max(.36,under+.012)),(w*.97,y,under)])
    loft('Hull',rings,paint)
    loft('CabinClosedRoof',[[(-.787,y,BASE),(-w,y,z),(0,y,z+.025),
                           (w,y,z),(.787,y,BASE)] for y,z,w in ROOF],paint)
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=(z-BASE)/max(.001,top-BASE)
    return (sg*(.787*(1-t)+w*t),y,z)

def details():
    configure()
    paint,glass,dark,chrome,hub,lamp,red,amber,plate=[bpy.data.materials[P+s] for s in
        ['Paint','Glass','Rubber','Chrome','Hub','Lamp','Tail','Amber','Plate']]
    for tag,cy,sg in [('FL',-1.15,1),('FR',-1.15,-1),('RL',1.40,1),('RR',1.40,-1)]:
        cb.build_wheel(P+'_Wheel_'+tag,sg*.800,cy,.290,.290,.175,[dark,hub])
    for name,y0,y1,normal in [('Windscreen',-.540,-.060,(0,-.61,.79)),
                             ('RearScreen',1.200,1.600,(0,.63,.78))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized(); v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.044,0,w-.044]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v); v += [tuple(Vector(p)-n*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontDoorGlass',[(-.505,.970),(-.015,1.310),(.105,1.335),(.405,1.335),(.405,.970)]),
            ('RearDoorGlass',[(.470,.970),(.470,1.335),(.865,1.335),(1.045,1.315),(1.045,.970)]),
            ('QuarterGlass',[(1.090,.970),(1.090,1.303),(1.190,1.270),(1.510,.990)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.20))
        h.tube('SideRubbing_'+tag,[(sg*.829,y,.505) for y in [-.79,.44,1.04]],.016,dark)
        for suffix,y in [('F',.31),('R',1.24)]:
            h.box('Handle_'+suffix+'_'+tag,(sg*.831,y,.843),(.027,.145,.043),dark)
        h.tube('DoorSeam_'+tag,[(sg*.845,.445,z) for z in [.925,.54,.25]],.0025,dark)
        h.box('Mirror_'+tag,(sg*.822,-.46,1.005),(.045,.16,.085),dark)
        h.box('SideIndicator_'+tag,(sg*.841,-.76,.650),(.020,.050,.045),amber)
        h.box('Headlamp_'+tag,(sg*.555,-2.168,.746),(.405,.032,.145),lamp)
        h.box('FrontCornerLamp_'+tag,(sg*.771,-2.164,.747),(.055,.030,.142),lamp)
        h.box('BumperIndicator_'+tag,(sg*.590,-2.190,.465),(.220,.020,.070),amber)
        # Rear lamps stop before the curved corners; no panel crosses the corner.
        h.box('Taillamp_'+tag,(sg*.535,2.174,.800),(.460,.026,.180),red)
        h.box('ReverseLamp_'+tag,(sg*.410,2.190,.750),(.190,.018,.065),lamp)
        h.box('RearIndicator_'+tag,(sg*.650,2.190,.750),(.190,.018,.065),amber)
    h.box('Grille',(0,-2.176,.751),(.650,.030,.139),dark)
    for i,z in enumerate([.709,.756,.798]):
        h.box('GrilleBar_'+str(i),(0,-2.195,z),(.640,.010,.009),chrome)
    for tag,sg in [('F',-1),('R',1)]:
        h.box('Bumper_'+tag,(0,sg*2.140,.474),(1.625,.120,.175),dark)
        h.tube('BumperChrome_'+tag,[(-.812,sg*2.05,.574),(-.780,sg*2.195,.574),
                                  (.780,sg*2.195,.574),(.812,sg*2.05,.574)],.009,chrome)
        h.box('Plate_'+tag,(0,sg*2.195,.463 if sg<0 else .782),(.340,.010,.105),plate)
    # Keep true measured extremities; wheelbase is unchanged.
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    for sg in [-1,1]:
        end=max(sg*v.co.y for o in obs for v in o.data.vertices)
        for o in obs:
            for v in o.data.vertices:
                if sg*v.co.y>1.80:
                    v.co.y=sg*(1.80+(sg*v.co.y-1.80)*(.40)/(end-1.80))
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=5.1,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def bounds():
    rows=[{'name':o.name,'world_bounds_metres':cb.world_bbox(o)}
          for o in bpy.context.scene.objects if o.type=='MESH']
    path=os.path.join(REF,'bounds-metres.json')
    with open(path,'w') as f:
        json.dump(rows,f,indent=2)
    print(json.dumps(rows))
