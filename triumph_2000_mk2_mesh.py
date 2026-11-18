"""Early (1969-1974) Triumph 2000 Mk2, local photographs 1, 3 and 4.

Photo 2 is a later TC: used only as a second view of the common glazing.
Register calibration supplied by commissioning session: 4.630 x 1.690 x
1.420 m; wheelbase 2.690 m. Neutral paint placeholder, not a colourway.
Front -Y; left +X. Shell is reusable for the 2500.
"""
import bpy
import math
import os
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h
from triumph_2000_mk1_mesh import loft

P = 'Triumph2000Mk2'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT,'citycars','4.5','triumph-2000-mk2.blend')
REF = os.path.join(ROOT,'citycars','references','triumph-2000-mk2')
# Image 1 is oblique: these are interpreted contour stations, not direct
# projected wheel positions. Cabin/door proportions checked in images 3/4.
BODY = [(-2.235,.750,.825),(-2.17,.807,.865),(-1.95,.833,.922),
        (-1.405,.845,.949),(-.90,.845,.965),(0,.845,.965),
        (1.285,.842,.965),(1.75,.827,.959),(2.16,.799,.939),
        (2.235,.775,.887)]
ROOF = [(-.91,.969,.790),(-.57,1.285,.720),(-.43,1.373,.700),
        (-.20,1.390,.698),(.65,1.395,.698),(.94,1.369,.705),
        (1.08,1.280,.720),(1.43,.973,.790)]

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
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    for suffix,col in [('Paint',(.5,.5,.5)),('Glass',(0,0,0)),
                       ('Tyre',(.015,.015,.015)),('Chrome',(.65,.65,.65)),
                       ('Lamp',(.91,.91,.86)),('Tail',(.65,.008,.012)),
                       ('Amber',(.85,.24,.008)),('Grille',(.025,.025,.025))]:
        cb.material(P+suffix,(*col,1))
    paint,glass,tyre,chrome,lamp,tail,amber,dark=[bpy.data.materials[P+s] for s in
        ['Paint','Glass','Tyre','Chrome','Lamp','Tail','Amber','Grille']]
    ys=sorted(set([r[0] for r in BODY]+[cy+.325*math.cos(i*math.pi/24)
                  for cy in [-1.405,1.285] for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.235
        for cy in [-1.405,1.285]:
            d=abs(y-cy)
            if d<.325:
                under=max(under,.302+math.sqrt(max(0,.325**2-d*d)))
        rings.append([(-w*.96,y,under),(-w,y,max(under+.008,.40)),
                      (-w,y,z-.11),(-w*.96,y,z),(0,y,z+.020),
                      (w*.96,y,z),(w,y,z-.11),(w,y,max(under+.008,.40)),
                      (w*.96,y,under)])
    loft('Hull',rings,paint)
    loft('CabinClosedRoof',[[(-.790,y,.960),(-w,y,z),(0,y,z+.025),
                            (w,y,z),(.790,y,.960)] for y,z,w in ROOF],paint)
    save()
    for name,y0,y1,normal in [('Windscreen',-.863,-.492,(0,-.72,.69)),
                              ('RearScreen',1.055,1.375,(0,.72,.69))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.046,0,w-.046]:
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
        h.mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('VentGlass',[(-.80,.999),(-.54,1.245),(-.53,.999)]),
            ('FrontDoorGlass',[(-.48,.999),(-.49,1.287),(-.38,1.333),(-.02,1.341),(-.02,.999)]),
            ('RearDoorGlass',[(.045,.999),(.045,1.341),(.65,1.340),(.70,1.326),(.70,.999)]),
            ('QuarterGlass',[(.765,.999),(.765,1.322),(.93,1.307),(1.29,.999)])]:
            pts=[]
            for y,z in yz:
                top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
                t=(z-.960)/(top-.960)
                pts.append((sg*(.790*(1-t)+w*t),y,z))
            h.panel(name+'_'+tag,pts,glass,(sg,0,.1))
        for ax,cy in [('F',-1.405),('R',1.285)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.800,cy,.302,.302,.165,[tyre,chrome])
        # Photograph 1: chrome at sill level, not a broad mid-door strip.
        h.tube('ChromeSideStrip_'+tag,[(sg*(h.interp(BODY,y,1)*.963+.007),y,.262)
                                     for y in [-1.03,0,.92]],.009,chrome)
        for j,y in enumerate([-.09,.76]):
            h.box('Handle_%s_%d'%(tag,j),(sg*.846,y,.873),(.022,.15,.025),chrome)
        # Horizontal three-section lamps remain entirely within the flat tail.
        h.box('TaillampSurround_'+tag,(sg*.551,2.240,.738),(.422,.030,.190),chrome)
        h.box('Taillamp_'+tag,(sg*.558,2.260,.738),(.190,.018,.151),tail)
        h.box('RearAmber_'+tag,(sg*.701,2.260,.738),(.092,.018,.151),amber)
        h.box('ReverseLamp_'+tag,(sg*.406,2.260,.738),(.095,.018,.151),lamp)
        for j,x in enumerate([.374,.596]):
            pts=[(sg*(x+.096*math.cos(i*math.tau/24)),-2.268,
                  .724+.096*math.sin(i*math.tau/24)) for i in range(24)]
            h.panel('Headlamp_%s_%d'%(tag,j),pts,lamp,(0,-1,0),.008,.025)
        h.box('FrontIndicator_'+tag,(sg*.740,-2.258,.755),(.098,.026,.070),amber)
        h.box('FrontSidelamp_'+tag,(sg*.740,-2.258,.674),(.098,.026,.064),lamp)
        h.tube('MirrorStem_'+tag,[(sg*.81,-.62,.965),(sg*.92,-.65,1.045)],.014,chrome)
        h.box('Mirror_'+tag,(sg*.93,-.65,1.069),(.12,.065,.075),chrome)
    # One continuous chrome-edged full-width nose; early fine horizontal bars.
    outline=[(-.790,-2.247,.697),(-.770,-2.247,.790),(-.660,-2.247,.831),
             (.660,-2.247,.831),(.770,-2.247,.790),(.790,-2.247,.697),
             (.755,-2.247,.620),(-.755,-2.247,.620)]
    h.panel('Grille',outline,dark,(0,-1,0),.012,.035)
    h.tube('GrilleSurround',outline+[outline[0]],.009,chrome)
    for i in range(8):
        h.box('GrilleBar_%d'%i,(0,-2.269,.640+i*.024),(.525,.016,.006),chrome)
    h.box('GrilleBadge',(0,-2.285,.730),(.095,.018,.052),chrome)
    h.box('RearPanel',(0,2.242,.738),(1.48,.024,.233),dark)
    for end,sg in [('F',-1),('R',1)]:
        h.tube('Bumper_'+end,[(-.823,sg*2.02,.465),(-.807,sg*2.22,.465),
                 (-.69,sg*2.29,.465),(.69,sg*2.29,.465),
                 (.807,sg*2.22,.465),(.823,sg*2.02,.465)],.025,chrome)
        h.box('Plate_'+end,(0,sg*2.28,.348 if sg<0 else .738),(.40,.024,.103),dark)
    objects=[o for o in scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for o in objects:
        for v in o.data.vertices:
            sg=-1 if v.co.y<0 else 1
            if abs(v.co.y)>1.85:
                v.co.y=sg*(1.85+(abs(v.co.y)-1.85)*.465/(ends[sg]-1.85))
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=5.4,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure()
    h.bounds(path)
