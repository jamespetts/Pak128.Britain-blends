"""T11 UK five-door liftback; four local photographs, dimension-calibrated profile.

Calibration supplied from Nissan Violet T11 infobox: 4.300 x 1.665 x
1.385 m, wheelbase 2.470 m. No level side photograph is available.
Neutral paint is a working material, not a selected production colour.
"""
import bpy
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'DatsunStanzaT11'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'nissan-stanza-t11.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'nissan-stanza-t11')
BODY = [(-2.10,.765,.805),(-1.94,.808,.830),(-1.27,.8325,.890),
        (-.90,.8325,.915),(.30,.8325,.925),(1.20,.8325,.935),
        (1.90,.810,.930),(2.10,.785,.910)]
ROOF = [(-.94,.928,.785),(-.39,1.350,.683),(-.18,1.360,.680),
        (.68,1.360,.680),(.87,1.350,.687),(1.93,.950,.782)]

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def build():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(x for x in vals if x=='METRIC')
    scene.unit_settings.scale_length=1
    colours={'Paint':(.55,.55,.55),'Glass':(0,0,0),'Rubber':(.025,.025,.025),
             'Chrome':(.62,.62,.62),'Hub':(.46,.46,.46),'Lamp':(.88,.88,.83),
             'Tail':(.65,.008,.012),'Amber':(.95,.28,.01),
             'Plate':(.88,.88,.84),'RearPlate':(.88,.65,.01)}
    mats={n:cb.material(P+n,(*rgb,1),roughness=.7) for n,rgb in colours.items()}
    for mat in mats.values():
        mat.use_fake_user=True
    paint=mats['Paint']
    axles=(-1.27,1.20)
    ys=sorted(set([r[0] for r in BODY]+[cy+.307*math.cos(i*math.pi/24)
                 for cy in axles for i in range(25)]))
    verts=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.205
        for cy in axles:
            d=abs(y-cy)
            if d<.307:
                under=max(under,.283+math.sqrt(max(0,.307**2-d*d)))
        verts.extend([(-w*.97,y,under),(-w,y,max(under+.01,.35)),
                      (-w,y,max(under+.02,z-.09)),(-w*.95,y,z),
                      (0,y,z+.018),(w*.95,y,z),
                      (w,y,max(under+.02,z-.09)),(w,y,max(under+.01,.35)),
                      (w*.97,y,under)])
    faces=[tuple(range(8,-1,-1)),tuple((len(ys)-1)*9+j for j in range(9))]
    for i in range(len(ys)-1):
        faces.extend([(i*9+j,(i+1)*9+j,(i+1)*9+(j+1)%9,i*9+(j+1)%9)
                      for j in range(9)])
    h.mesh('Hull',verts,faces,paint)
    verts=[]
    for y,z,w in ROOF:
        verts.extend([(-.787,y,.913),(-w,y,z),(0,y,z+.025),
                      (w,y,z),(.787,y,.913)])
    faces=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        faces.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5)
                      for j in range(5)])
    h.mesh('CabinClosedRoof',verts,faces,paint)
    for tag,cy,sg in [('FL',axles[0],1),('FR',axles[0],-1),
                       ('RL',axles[1],1),('RR',axles[1],-1)]:
        cb.build_wheel(P+'_Wheel_'+tag,sg*.7875,cy,.283,.283,.165,
                       [mats['Rubber'],mats['Hub']])
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=(z-.913)/(top-.913)
    return (sg*(.787*(1-t)+w*t),y,z)

def details():
    configure()
    m={k:bpy.data.materials[P+k] for k in
       ['Paint','Glass','Rubber','Chrome','Lamp','Tail','Amber','Plate','RearPlate']}
    for name,y0,y1,normal in [('Windscreen',-.895,-.435,(0,-.61,.79)),
                              ('RearScreen',.925,1.835,(0,.354,.935))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v)
        v += [tuple(Vector(p)-n*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,v,f,m['Glass'])
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontDoorGlass',[(-.85,.955),(-.365,1.315),(.14,1.322),(.14,.955)]),
            ('RearDoorGlass',[(.205,.955),(.205,1.322),(.67,1.322),(.78,1.305),(.90,.955)]),
            ('QuarterGlass',[(.98,.955),(.87,1.285),(1.77,.955)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],
                    m['Glass'],(sg,0,.25))
        for name,y in [('Front',.035),('Rear',.83)]:
            h.box('Handle_'+name+'_'+tag,(sg*.827,y,.845),(.025,.135,.046),m['Rubber'])
            h.box('HandleChrome_'+name+'_'+tag,(sg*.843,y,.857),(.012,.112,.018),m['Chrome'])
        for name,yz in [('Front',[(-.89,.91),(-.82,.56),(-.70,.22)]),
                        ('B',[(.18,.92),(.18,.23)]),
                        ('Rear',[(.94,.92),(.99,.65),(.86,.49),(.82,.24)])]:
            h.tube('DoorSeam'+name+'_'+tag,[(sg*.834,y,z) for y,z in yz],.0025,m['Rubber'])
        h.tube('RubbingStrip_'+tag,[(sg*.834,y,.51) for y in [-.89,.18,.82]],.022,m['Rubber'])
        h.tube('RubbingChrome_'+tag,[(sg*.835,y,.535) for y in [-.89,.18,.82]],.006,m['Chrome'])
        h.box('MirrorMount_'+tag,(sg*.797,-.77,.98),(.06,.11,.075),m['Rubber'])
        h.box('Mirror_'+tag,(sg*.859,-.77,1.015),(.10,.17,.10),m['Rubber'])
        # Separate rectangular lamps on the rear plane, wholly inside its local width.
        h.box('Taillamp_'+tag,(sg*.555,2.104,.747),(.43,.032,.195),m['Tail'])
        h.box('RearAmber_'+tag,(sg*.70,2.124,.795),(.135,.012,.085),m['Amber'])
        h.box('ReverseLamp_'+tag,(sg*.415,2.124,.795),(.13,.012,.085),m['Lamp'])
        h.box('Headlamp_'+tag,(sg*.535,-2.104,.735),(.39,.032,.155),m['Lamp'])
        h.box('FrontCornerLamp_'+tag,(sg*.75,-2.098,.735),(.06,.025,.15),m['Lamp'])
        h.box('FrontIndicator_'+tag,(sg*.57,-2.156,.495),(.20,.024,.062),m['Amber'])
    h.box('Grille',(0,-2.108,.736),(.65,.035,.155),m['Rubber'])
    for z in [.670,.747,.815]:
        h.box('GrilleChrome'+str(z),(0,-2.13,z),(.65,.009,.008),m['Chrome'])
    for x in [-.21,0,.21]:
        h.box('GrilleDivider'+str(x),(x,-2.13,.745),(.012,.012,.12),m['Rubber'])
    for tag,sg in [('F',-1),('R',1)]:
        h.box('Bumper_'+tag,(0,sg*2.10,.465),(1.60,.10,.17),m['Rubber'])
        h.box('BumperChrome_'+tag,(0,sg*2.145,.55),(1.58,.01,.014),m['Chrome'])
        for side_sign in [-1,1]:
            h.box('BumperReturn_'+tag+str(side_sign),(side_sign*.805,sg*1.99,.47),(.045,.24,.16),m['Rubber'])
    h.box('RearPlatePanel',(0,2.116,.735),(.65,.025,.23),m['Rubber'])
    h.box('Plate_R',(0,2.137,.73),(.46,.016,.12),m['RearPlate'])
    h.box('Plate_F',(0,-2.157,.48),(.46,.030,.12),m['Plate'])
    # Keep the specified total length including the front plate and rear bumper.
    # End-only correction leaves both axle centres and all cabin stations fixed.
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH':
            continue
        for v in ob.data.vertices:
            if v.co.y < -1.87:
                v.co.y=-1.87+(v.co.y+1.87)*(.28/.302)
    h.tube('TailgateLowerSeam',[(-.775,2.11,.875),(0,2.11,.875),(.775,2.11,.875)],.003,m['Rubber'])
    h.tube('RearWiper',[(.03,1.79,1.025),(.43,1.51,1.13)],.009,m['Rubber'])
    # The published width is body width, excluding mirrors.
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=5.2,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure()
    h.bounds(path)
