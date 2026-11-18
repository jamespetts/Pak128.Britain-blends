"""UK Spitfire 1500, raised hood; photograph-derived Stage A shell.

Reference 1: Federal 1500 hood only. Reference 3: UK body and chrome
bumpers, no accessory rack. Reference 2: shared bonnet detail only.
Reference 4 is MkIII exclusion evidence. Dimensions supplied from
triumphspitfire.com: 3.785 x 1.488 x 1.162 m, wheelbase 2.110 m.
Paint is a neutral placeholder, not a selected historical colourway.
"""
import bpy
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT = os.path.dirname(__file__)
P = 'TriumphSpitfire1500'
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'triumph-spitfire-1500.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'triumph-spitfire')
BODY = [(-1.80,.605,.625),(-1.70,.688,.675),(-1.40,.728,.710),
        (-1.12,.744,.725),(-.70,.723,.725),(-.43,.700,.745),
        (0,.694,.710),(.50,.720,.735),(.99,.744,.775),
        (1.50,.728,.775),(1.79,.690,.755)]
ROOF = [(-.48,.746,.622),(-.15,1.104,.557),(-.055,1.132,.555),
        (.20,1.144,.557),(.52,1.142,.558),(.67,1.115,.574),
        (.85,.940,.607),(1.035,.754,.630)]

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def loft(name,rings,mat):
    n=len(rings[0])
    v=[p for r in rings for p in r]
    f=[tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+j for j in range(n))]
    for i in range(len(rings)-1):
        f.extend([(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)])
    return h.mesh(name,v,f,mat)

def build():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    paint=cb.material(P+'Paint',(.5,.5,.5,1))
    hood=cb.material(P+'SoftTop',(.025,.025,.025,1),.95)
    glass=cb.material(P+'Glazing',(0,0,0,1),.8)
    rubber=cb.material(P+'Rubber',(.012,.012,.012,1),.9)
    chrome=cb.material(P+'Chrome',(.65,.65,.65,1),.25,.7)
    lamp=cb.material(P+'Lamp',(.94,.94,.88,1))
    red=cb.material(P+'Tail',(.65,.015,.012,1))
    amber=cb.material(P+'Amber',(.95,.32,.01,1))
    # True small-radius openings; tyre radius is 0.265 m.
    ys=sorted(set([a[0] for a in BODY]+
        [cy+.282*math.cos(i*math.pi/24) for cy in (-1.12,.99) for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.205
        for cy in (-1.12,.99):
            d=abs(y-cy)
            if d<.282:
                under=max(under,.265+math.sqrt(max(0,.282**2-d*d)))
        # Wing tops and lower central bonnet/deck give the shallow body crown.
        rings.append([(-w*.96,y,under),(-w,y,max(.34,under+.008)),
                      (-w*.99,y,max(under+.016,z-.10)),(-w*.87,y,z),
                      (-w*.52,y,z-.025),(0,y,z-.030),
                      (w*.52,y,z-.025),(w*.87,y,z),
                      (w*.99,y,max(under+.016,z-.10)),
                      (w,y,max(.34,under+.008)),(w*.96,y,under)])
    loft('Hull',rings,paint)
    # Separate closed cloth cabin, with multiple longitudinal crown stations.
    rings=[]
    for y,z,w in ROOF:
        rings.append([(-.630,y,.701),(-w,y,z),
                      (-w*.65,y,z+.014),(0,y,z+.018),
                      (w*.65,y,z+.014),(w,y,z),(.630,y,.701)])
    loft('SoftTopClosed',rings,hood)
    for tag,sg,cy in [('FL',1,-1.12),('FR',-1,-1.12),
                      ('RL',1,.99),('RR',-1,.99)]:
        cb.build_wheel(P+'_Wheel_'+tag,sg*.699,cy,.265,.265,.145,[rubber,chrome])
    save()
    # Screens follow the sampled crown; each is a separate closed panel.
    for name,ya,yb,n in [('Windscreen',-.455,-.17,(0,-.735,.678)),
                          ('RearWindow',.715,.975,(0,.72,.69))]:
        rows=[ya]+[r[0] for r in ROOF if ya<r[0]<yb]+[yb]
        verts=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                verts.append((x,y,z+.018*(1-abs(x)/w)))
        # Each strip is closed; join strips into one named object.
        pieces=[]
        for i in range(len(rows)-1):
            pts=[verts[i*3],verts[i*3+1],verts[i*3+2],
                 verts[(i+1)*3+2],verts[(i+1)*3+1],verts[(i+1)*3]]
            pieces.append(h.panel(name+str(i),pts,glass,n))
        bpy.ops.object.select_all(action='DESELECT')
        for o in pieces: o.select_set(True)
        bpy.context.view_layer.objects.active=pieces[0]
        bpy.ops.object.join()
        pieces[0].name=P+'_'+name
    def side(y,z,sg):
        top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
        t=(z-.701)/(top-.701)
        return (sg*(.630*(1-t)+w*t),y,z)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('DoorGlass',[(-.405,.754),(-.125,1.075),(.40,1.087),(.44,.755)]),
            ('HoodQuarterWindow',[(.51,.770),(.49,1.083),(.63,1.063),(.91,.793)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,0))
        h.box('Handle_'+tag,(sg*.706,.36,.655),(.025,.125,.026),chrome)
        h.tube('DoorSeam_'+tag,[(sg*.711,.49,.710),(sg*.716,.49,.32),
                               (sg*.707,.43,.23)],.0025,rubber)
        # Round lamps in the raised wing ends, not above the bonnet.
        pts=[(sg*.535+.103*math.cos(i*math.tau/20),-1.793,
              .574+.103*math.sin(i*math.tau/20)) for i in range(20)]
        h.panel('Headlamp_'+tag,pts,lamp,(0,-1,0),.014,.07)
        h.tube('LampRim_'+tag,pts+[pts[0]],.009,chrome)
        h.box('Indicator_'+tag,(sg*.52,-1.797,.340),(.16,.035,.065),amber)
        # Tail lamps stay wholly on the flat rear face.
        h.box('Taillamp_'+tag,(sg*.477,1.795,.613),(.285,.035,.135),red)
        h.box('ReverseLamp_'+tag,(sg*.400,1.817,.613),(.065,.018,.10),lamp)
        h.tube('BonnetRidge_'+tag,[(sg*.53,-1.68,.670),
            (sg*.59,-1.12,.720),(sg*.57,-.49,.735)],.006,paint)
    h.box('Grille',(0,-1.810,.440),(.86,.035,.13),rubber)
    for i in range(6):
        h.box('GrilleBar'+str(i),(0,-1.831,.391+i*.019),(.82,.008,.005),chrome)
    for tag,sg in [('F',-1),('R',1)]:
        h.tube('Bumper_'+tag,[(-.697,sg*1.59,.373),(-.690,sg*1.77,.373),
             (-.60,sg*1.865,.373),(0,sg*1.865,.373),
             (.60,sg*1.865,.373),(.690,sg*1.77,.373),(.697,sg*1.59,.373)],.0275,chrome)
        h.box('Plate_'+tag,(0,sg*1.819,.530 if sg==1 else .292),(.38,.026,.09),rubber)
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=4.6,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure()
    h.bounds(path)
