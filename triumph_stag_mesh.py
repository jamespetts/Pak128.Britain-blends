"""Stage A Triumph Stag factory hardtop; shape from local photographs 1--4.

Calibration supplied in build brief: Wikipedia Triumph Stag, 4.394 x 1.613 x
1.257 m, wheelbase 2.540 m. Photograph 1 is oblique and open-roof; 2/3
govern hardtop geometry. Federal marker lights and bumper additions omitted.
"""
import bpy
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'TriumphStag'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'triumph-stag.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'triumph-stag')
# y, half-width, wing/deck height. Long bonnet, lightly rising rear haunch.
BODY = [(-2.14,.708,.734),(-2.05,.770,.765),(-1.80,.801,.790),
        (-1.43,.8065,.805),(-.76,.8065,.817),(0,.8065,.821),
        (.74,.8065,.836),(1.11,.8065,.848),(1.65,.793,.843),
        (2.05,.760,.795),(2.14,.710,.771)]
# y, roof-edge height, roof-edge half-width.
ROOF = [(-.775,.827,.731),(-.380,1.202,.636),
        (-.280,1.229,.634),(.20,1.232,.637),
        (.67,1.223,.644),(.80,1.190,.655),(1.16,.864,.742)]

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def loft(name,rings,mat):
    n=len(rings[0])
    verts=[v for ring in rings for v in ring]
    faces=[tuple(range(n-1,-1,-1)),
           tuple((len(rings)-1)*n+j for j in range(n))]
    for i in range(len(rings)-1):
        faces.extend([(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
                      for j in range(n)])
    return h.mesh(name,verts,faces,mat)

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=(z-.812)/(top-.812)
    return (sg*(.745*(1-t)+w*t),y,z)

def build():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral paint placeholder, not a selected historical colourway.
    paint=cb.material(P+'Paint',(.5,.5,.5,1))
    glass=cb.material(P+'Glass',(0,0,0,1),.7)
    chrome=cb.material(P+'Chrome',(.65,.65,.65,1),.25,.8)
    dark=cb.material(P+'Rubber',(.016,.016,.016,1),.9)
    lamp=cb.material(P+'Lamp',(.88,.88,.80,1))
    red=cb.material(P+'Tail',(.65,.015,.012,1))
    amber=cb.material(P+'Amber',(.9,.25,.015,1))
    ys=sorted(set([s[0] for s in BODY]+[cy+.313*math.cos(i*math.pi/24)
                   for cy in [-1.43,1.11] for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.198
        for cy in [-1.43,1.11]:
            d=abs(y-cy)
            if d<.313:
                under=max(under,.290+math.sqrt(max(0,.313**2-d*d)))
        rings.append([(-w*.97,y,under),(-w,y,max(under+.008,.34)),
                      (-w,y,max(under+.015,z-.06)),(-w*.94,y,z),
                      (0,y,z+.014),(w*.94,y,z),
                      (w,y,max(under+.015,z-.06)),(w,y,max(under+.008,.34)),
                      (w*.97,y,under)])
    loft('Hull',rings,paint)
    loft('HardtopClosed',[[(-.745,y,.812),(-w,y,z),(0,y,z+.025),
                           (w,y,z),(.745,y,.812)] for y,z,w in ROOF],paint)
    for tag,cy,sg in [('FL',-1.43,1),('FR',-1.43,-1),
                      ('RL',1.11,1),('RR',1.11,-1)]:
        cb.build_wheel(P+'_Wheel_'+tag,sg*.756,cy,.290,.290,.175,[dark,chrome])
    save()

def details():
    configure()
    paint,glass,chrome,dark,lamp,red,amber=[bpy.data.materials[P+s]
        for s in ['Paint','Glass','Chrome','Rubber','Lamp','Tail','Amber']]
    for name,y0,y1,n in [('Windscreen',-.737,-.410,(0,-.69,.73)),
                          ('RearScreen',.823,1.115,(0,.68,.74))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        verts=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            verts.extend([(x,y,z+.025*(1-abs(x)/w)) for x in [-w+.04,0,w-.04]])
        # Sampled crowned screens, each a separate closed panel.
        normal=Vector(n).normalized()
        verts=[tuple(Vector(v)+normal*.015) for v in verts]
        k=len(verts)
        verts += [tuple(Vector(v)-normal*.03) for v in verts]
        faces=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                faces.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        faces.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,verts,faces,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('Quarterlight',[(-.706,.848),(-.413,1.139),(-.420,.848)]),
            ('DoorGlass',[(-.385,.848),(-.374,1.167),(.285,1.181),(.299,.848)]),
            ('RearQuarterGlass',[(.400,.853),(.400,1.179),(.658,1.173),
                                  (.767,1.143),(1.051,.874)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.23))
        # Exposed polished transverse rollover-bar uprights. The longitudinal
        # T-member is beneath the fitted hardtop and remains inside the shell.
        h.panel('TBarUpright_'+tag,[side(y,z,sg) for y,z in
                [(.315,.824),(.315,1.204),(.385,1.204),(.385,.825)]],
                chrome,(sg,0,.23),.016,.032)
        h.tube('WaistTrim_'+tag,[(sg*(h.interp(BODY,y,1)+.004),y,z)
                for y,z in [(-1.02,.666),(-.75,.675),(.30,.680),(1.70,.688)]],.006,chrome)
        h.box('SillTrim_'+tag,(sg*.790,-.11,.232),(.025,1.88,.070),chrome)
        h.box('Handle_'+tag,(sg*.807,.199,.747),(.027,.157,.040),chrome)
        h.tube('DoorSeam_'+tag,[(sg*.808,y,z) for y,z in
                [(.335,.813),(.335,.49),(.302,.279),(-.755,.279),(-.785,.792)]],.0025,dark)
        h.box('SideBadge_'+tag,(sg*.777,1.853,.648),(.025,.190,.048),dark)
        h.box('SideBadgeChrome_'+tag,(sg*.791,1.853,.648),(.008,.132,.012),chrome)
    h.box('TBarLongitudinal',(0,.12,1.175),(.055,.90,.045),dark)
    # Full-width recessed grille and four round lamps, with slim bright surround.
    outline=[(-.715,-2.145,.577),(-.771,-2.145,.647),(-.710,-2.145,.743),
             (.710,-2.145,.743),(.771,-2.145,.647),(.715,-2.145,.577)]
    h.panel('Grille',outline,dark,(0,-1,0),.012,.032)
    h.tube('GrilleSurround',outline+[outline[0]],.012,chrome)
    for j,z in enumerate([.609,.647,.685,.723]):
        h.box('GrilleSlat%d'%j,(0,-2.164,z),(1.40,.015,.007),chrome)
    for j,x in enumerate([-.580,-.365,.365,.580]):
        pts=[(x+.091*math.cos(i*math.tau/20),-2.169,
              .660+.091*math.sin(i*math.tau/20)) for i in range(20)]
        h.panel('Headlamp%d'%j,pts,lamp,(0,-1,0),.009,.045)
    h.box('GrilleBadge',(0,-2.180,.665),(.110,.022,.105),chrome)
    h.box('GrilleBadgeInset',(0,-2.190,.665),(.080,.014,.077),dark)
    for tag,sg in [('L',1),('R',-1)]:
        h.box('FrontIndicator_'+tag,(sg*.716,-2.156,.660),(.058,.033,.127),amber)
    rear=[(-.70,2.145,.555),(-.753,2.145,.626),(-.70,2.145,.762),
          (.70,2.145,.762),(.753,2.145,.626),(.70,2.145,.555)]
    h.panel('RearRecess',rear,dark,(0,1,0),.012,.033)
    h.tube('RearSurround',rear+[rear[0]],.010,chrome)
    for tag,sg in [('L',1),('R',-1)]:
        h.box('Taillamp_'+tag,(sg*.506,2.164,.652),(.325,.035,.118),red)
        h.box('ReverseLamp_'+tag,(sg*.370,2.186,.652),(.049,.015,.091),lamp)
    for tag,sg in [('F',-1),('R',1)]:
        h.tube('Bumper_'+tag,[(-.778,sg*1.91,.462),(-.782,sg*2.08,.462),
                (-.691,sg*2.166,.462),(0,sg*2.173,.462),
                (.691,sg*2.166,.462),(.782,sg*2.08,.462),(.778,sg*1.91,.462)],.024,chrome)
        h.box('Plate_'+tag,(0,sg*2.160,.544),(.365,.021,.089),dark)
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=5.1,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure()
    h.bounds(path)

def finish_fit():
    """Keep the covered T-member inside the hardtop and badges inside length."""
    for name in ['TBarLongitudinal','GrilleBadge','GrilleBadgeInset']:
        bpy.data.objects.remove(bpy.data.objects[P+'_'+name],do_unlink=True)
    h.box('TBarLongitudinal',(0,.12,1.175),(.055,.90,.045),bpy.data.materials[P+'Rubber'])
    h.box('GrilleBadge',(0,-2.180,.665),(.110,.022,.105),bpy.data.materials[P+'Chrome'])
    h.box('GrilleBadgeInset',(0,-2.190,.665),(.080,.014,.077),bpy.data.materials[P+'Rubber'])
    save()
