"""Triumph 2000 Mk1; shape from the four local triumph-2000 photographs.

Calibration supplied from Triumph 2000 Register: 4.410 x 1.650 x 1.420,
wheelbase 2.690 metres. Front -Y. Neutral paint is a colourway placeholder.
"""
import bpy
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'Triumph2000'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT,'citycars','4.5','triumph-2000-mk1.blend')
REF = os.path.join(ROOT,'citycars','references','triumph-2000')
BODY = [(-2.135,.735,.825),(-2.06,.795,.870),(-1.80,.819,.914),
        (-1.425,.825,.940),(-.90,.825,.957),(0,.825,.957),
        (1.265,.823,.957),(1.75,.807,.950),(2.08,.776,.920),
        (2.135,.755,.880)]
ROOF = [(-.91,.966,.772),(-.57,1.285,.705),(-.43,1.373,.687),
        (-.20,1.390,.686),(.65,1.395,.686),(.94,1.369,.693),
        (1.08,1.280,.708),(1.43,.967,.772)]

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
        f.extend([(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for j in range(n)])
    return h.mesh(name,v,f,mat)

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
                   for cy in [-1.425,1.265] for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.235
        for cy in [-1.425,1.265]:
            d=abs(y-cy)
            if d<.325:
                under=max(under,.302+math.sqrt(max(0,.325**2-d*d)))
        rings.append([(-w*.96,y,under),(-w,y,max(under+.008,.40)),
                      (-w,y,z-.11),(-w*.96,y,z),(0,y,z+.020),
                      (w*.96,y,z),(w,y,z-.11),(w,y,max(under+.008,.40)),
                      (w*.96,y,under)])
    loft('Hull',rings,paint)
    loft('CabinClosedRoof',[[(-.772,y,.950),(-w,y,z),(0,y,z+.025),
                            (w,y,z),(.772,y,.950)] for y,z,w in ROOF],paint)
    save()
    # Each screen samples its supporting crown, with margins below roof edges.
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
            ('VentGlass',[(-.80,.993),(-.54,1.245),(-.53,.993)]),
            ('FrontDoorGlass',[(-.48,.993),(-.49,1.287),(-.38,1.333),(-.02,1.341),(-.02,.993)]),
            ('RearDoorGlass',[(.045,.993),(.045,1.341),(.65,1.340),(.70,1.326),(.70,.993)]),
            ('QuarterGlass',[(.765,.993),(.765,1.322),(.93,1.307),(1.29,.993)])]:
            pts=[]
            for y,z in yz:
                top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
                t=(z-.950)/(top-.950)
                pts.append((sg*(.772*(1-t)+w*t),y,z))
            h.panel(name+'_'+tag,pts,glass,(sg,0,.1))
        for ax,cy in [('F',-1.425),('R',1.265)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.780,cy,.302,.302,.165,[tyre,chrome])
        h.tube('ChromeSideStrip_'+tag,[(sg*(h.interp(BODY,y,1)*.974+.007),y,min(.922,h.interp(BODY,y,2)-.025))
                                      for y in [-2.0,-.9,0,1.4,2.03]],.009,chrome)
        for j,y in enumerate([-.09,.76]):
            h.box('Handle_%s_%d'%(tag,j),(sg*.827,y,.865),(.022,.15,.025),chrome)
        # Mk1 lamps are narrow upright units on the flat rear face, inside corners.
        h.box('TaillampSurround_'+tag,(sg*.672,2.139,.731),(.143,.032,.302),chrome)
        h.box('Taillamp_'+tag,(sg*.672,2.160,.701),(.113,.018,.198),tail)
        h.box('RearAmber_'+tag,(sg*.672,2.160,.838),(.113,.018,.067),amber)
        # Distinct oval-like paired headlamp surrounds, not the Mk2 full-width nose.
        pts=[(sg*(.55+.225*math.cos(i*math.tau/24)),-2.141,
              .747+.118*math.sin(i*math.tau/24)) for i in range(24)]
        h.panel('HeadlampSurround_'+tag,pts,chrome,(0,-1,0),.012,.035)
        for j,x in enumerate([.444,.649]):
            pts=[(sg*(x+.086*math.cos(i*math.tau/20)),-2.166,
                  .747+.086*math.sin(i*math.tau/20)) for i in range(20)]
            h.panel('Headlamp_%s_%d'%(tag,j),pts,lamp,(0,-1,0),.008,.025)
        h.box('FrontIndicator_'+tag,(sg*.678,-2.148,.568),(.180,.032,.075),amber)
    h.box('Grille',(0,-2.150,.562),(1.10,.035,.142),dark)
    for i in range(5):
        h.box('GrilleBar_%d'%i,(0,-2.174,.503+i*.029),(1.12,.016,.008),chrome)
    for end,sg in [('F',-1),('R',1)]:
        h.tube('Bumper_'+end,[(-.805,sg*1.91,.415),(-.79,sg*2.12,.415),
                 (-.66,sg*2.18,.415),(.66,sg*2.18,.415),
                 (.79,sg*2.12,.415),(.805,sg*1.91,.415)],.025,chrome)
        for tag,x in [('L',.56),('R',-.56)]:
            h.box('Overrider_'+end+tag,(x,sg*2.162,.467),(.065,.075,.210),chrome)
        h.box('Plate_'+end,(0,sg*2.17,.351 if sg<0 else .718),(.40,.024,.103),dark)
    # The photograph shows a very shallow bonnet intake/raised centre pressing.
    h.tube('BonnetIntakeLip',[(-.23,-1.66,.956),(0,-1.66,.969),(.23,-1.66,.956)],.009,chrome)
    # Fit only extremities; retain measured axle stations and width.
    objects=[o for o in scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for o in objects:
        for v in o.data.vertices:
            sg=-1 if v.co.y<0 else 1
            if abs(v.co.y)>1.80:
                v.co.y=sg*(1.80+(abs(v.co.y)-1.80)*(.405)/(ends[sg]-1.80))
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=5.0,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure()
    h.bounds(path)

def fit_side_trim():
    configure()
    for tag,sg in [('L',1),('R',-1)]:
        o=bpy.data.objects[P+'_ChromeSideStrip_'+tag]
        bpy.data.objects.remove(o,do_unlink=True)
        h.tube('ChromeSideStrip_'+tag,[(sg*(h.interp(BODY,y,1)*.974+.007),y,
               min(.922,h.interp(BODY,y,2)-.025)) for y in [-2.0,-.9,0,1.4,2.03]],
               .009,bpy.data.materials[P+'Chrome'])
    save()
