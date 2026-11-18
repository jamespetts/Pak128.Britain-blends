"""Photograph-referenced BMW E21, six-cylinder front, Stage A metres master.

Reference 1 supplies the shell; 3 the rear; 4 the twin-lamp nose.
Published calibration supplied by the commissioner: 4.355/1.610/1.380 m,
wheelbase 2.563 m. The non-orthographic profile's apparent WB/L is ~.63,
not the published .589; its pixel positions are not exact metre stations.
"""
import os
import math
import json
import bpy
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT = os.path.dirname(__file__)
P = 'BMW3E21'
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'bmw-e21.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'bmw-e21')
FA, RA = -1.3675, 1.1955
# y, maximum half-width, shoulder/deck height. Low flat bonnet, separate boot.
BODY = [(-2.1075,.716,.755),(-2.070,.762,.790),(-1.90,.790,.820),
        (-1.3675,.805,.865),(-.920,.805,.910),(0,.805,.922),
        (.850,.805,.930),(1.300,.800,.928),(1.850,.785,.890),
        (2.080,.752,.860),(2.1075,.735,.825)]
# y, roof side-edge height, roof half-width. Narrow pillars and flat long roof.
ROOF = [(-.940,.916,.765),(-.800,1.050,.736),(-.460,1.335,.666),
        (-.360,1.355,.657),(.810,1.355,.657),(.950,1.337,.670),
        (1.405,.954,.757),(1.470,.937,.765)]


def configure():
    h.P, h.MASTER, h.REF, h.BODY, h.ROOF = P, MASTER, REF, BODY, ROOF


def save():
    bpy.context.view_layer.update()
    os.makedirs(os.path.dirname(MASTER), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)


def mat(s):
    return bpy.data.materials[P+s]


def shell():
    configure()
    scene = bpy.data.scenes.get(P+'StageA') or bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene = scene
    for ob in list(scene.objects):
        if ob.name.startswith(P+'_'):
            bpy.data.objects.remove(ob, do_unlink=True)
    vals = [i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system = next(v for v in vals if v == 'METRIC')
    scene.unit_settings.scale_length = 1
    for name,rgb in [('Paint',(.50,.50,.50)),('Glass',(0,0,0)),
                     ('Rubber',(.018,.018,.018)),('Chrome',(.65,.65,.65)),
                     ('Hub',(.42,.42,.42)),('Lamp',(.90,.90,.85)),
                     ('Tail',(.65,.012,.015)),('Amber',(.92,.25,.008)),
                     ('Plate',(.82,.82,.80))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.65)
    ys = sorted(set([r[0] for r in BODY]+[
        cy+.328*math.cos(i*math.pi/32) for cy in (FA,RA) for i in range(33)]))
    verts = []
    for y in ys:
        w,z = h.interp(BODY,y,1),h.interp(BODY,y,2)
        under = .235
        for cy in (FA,RA):
            d = abs(y-cy)
            if d < .328:
                under = max(under,.300+math.sqrt(max(0,.328**2-d*d)))
        verts.extend([(-w*.96,y,under),(-w,y,max(under+.006,.385)),
                      (-w,y,max(under+.012,z-.100)),(-w*.96,y,z),
                      (-w*.50,y,z+.010),(0,y,z+.015),(w*.50,y,z+.010),
                      (w*.96,y,z),(w,y,max(under+.012,z-.100)),
                      (w,y,max(under+.006,.385)),(w*.96,y,under)])
    f = [tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    h.mesh('Hull',verts,f,mat('Paint'))
    verts = []
    for y,z,w in ROOF:
        base = h.interp(BODY,y,2)-.020
        verts.extend([(-.765,y,base),(-w,y,z),(0,y,z+.025),
                      (w,y,z),(.765,y,base)])
    f = [tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    h.mesh('Cabin',verts,f,mat('Paint'))
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in [('F',FA),('R',RA)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.760,cy,.300,.300,.175,
                           [mat('Rubber'),mat('Hub')])
    save()


def side(y,z,sg):
    top,w = h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    base = h.interp(BODY,y,2)-.020
    t = (z-base)/(top-base)
    return (sg*(.765*(1-t)+w*t),y,z)


def glazing():
    configure()
    for name,y0,y1,normal in [('Windscreen',-.900,-.475,(0,-.67,.74)),
                               ('RearScreen',.985,1.390,(0,.67,.74))]:
        rows = [y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n = Vector(normal).normalized()
        v = []
        for y in rows:
            z,w = h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.035,0,w-.035]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k = len(v)
        v += [tuple(Vector(p)-n*.030) for p in v]
        f = []
        for i in range(len(rows)-1):
            for j in range(2):
                q = (i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f += [q,tuple(a+k for a in reversed(q))]
        rim = [0,1,2]+[i*3+2 for i in range(1,len(rows))]+[
            (len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,v,f,mat('Glass'))
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('DoorGlass',[(-.835,.949),(-.755,1.050),(-.435,1.310),
                          (-.350,1.323),(.300,1.323),(.310,.949)]),
            ('QuarterGlass',[(.375,.950),(.365,1.323),(.800,1.323),
                             (.910,1.305),(1.155,1.083),(1.175,1.025),
                             (1.120,.961)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],
                    mat('Glass'),(sg,0,.22))
            trim = [tuple(Vector(side(y,z,sg))+Vector((sg*.018,0,.004))) for y,z in yz]
            h.tube(name+'Trim_'+tag,trim+[trim[0]],.007,mat('Chrome'))
    save()


def disc(name,x,y,z,r,m):
    pts = [(x+r*math.cos(i*math.tau/20),y,z+r*math.sin(i*math.tau/20)) for i in range(20)]
    return h.panel(name,pts,m,(0,-1,0),.014,.030)


def details():
    configure()
    for end,sg in [('F',-1),('R',1)]:
        # Slim wrapped chrome bumpers with a black rubber centre strip.
        pts = [(-.786,sg*1.860,.460),(-.786,sg*2.045,.460),
               (-.725,sg*2.135,.460),(-.640,sg*2.1425,.460),
               (.640,sg*2.1425,.460),(.725,sg*2.135,.460),
               (.786,sg*2.045,.460),(.786,sg*1.860,.460)]
        h.tube('Bumper_'+end,pts,.035,mat('Chrome'))
        h.tube('BumperRubber_'+end,[(x,y+sg*.024,z+.002) for x,y,z in pts],
               .017,mat('Rubber'))
        h.box('Plate_'+end,(0,sg*2.132,.350),(.410,.025,.105),mat('Plate'))
    # The six-cylinder front alone: four circular lamps, broad black grille,
    # central upright pair of kidneys and amber outside corner indicators.
    h.box('Grille',(0,-2.108,.651),(1.390,.030,.237),mat('Rubber'))
    for sg,tag in [(1,'L'),(-1,'R')]:
        for i,x in enumerate([.375,.575]):
            disc('HeadlampRim_'+tag+str(i),sg*x,-2.128,.658,.093,mat('Chrome'))
            disc('Headlamp_'+tag+str(i),sg*x,-2.145,.658,.080,mat('Lamp'))
        kidney = [(sg*.018,-2.140,.544),(sg*.115,-2.140,.552),
                  (sg*.140,-2.140,.757),(sg*.020,-2.140,.769)]
        h.panel('Kidney_'+tag,kidney,mat('Rubber'),(0,-1,0))
        h.tube('KidneySurround_'+tag,[(x,y-.018,z) for x,y,z in kidney+[kidney[0]]],
               .009,mat('Chrome'))
        h.panel('FrontIndicator_'+tag,[(sg*.685,-2.110,.550),
                (sg*.752,-2.080,.560),(sg*.742,-2.080,.748),
                (sg*.677,-2.110,.756)],mat('Amber'),(0,-1,0),.015,.040)
        # Broad horizontal rear lamps, white inner strip and amber outer section.
        h.box('Taillamp_'+tag,(sg*.511,2.111,.719),(.430,.030,.165),mat('Tail'))
        h.box('ReverseLamp_'+tag,(sg*.319,2.132,.719),(.047,.020,.153),mat('Lamp'))
        h.box('RearIndicator_'+tag,(sg*.706,2.120,.719),(.070,.035,.165),mat('Amber'))
        ys = [-.990,-.100,.700]
        h.tube('SideStrip_'+tag,[(sg*(h.interp(BODY,y,1)+.002),y,.467) for y in ys],
               .018,mat('Rubber'))
        h.tube('SideStripRear_'+tag,[(sg*(h.interp(BODY,y,1)+.002),y,.467) for y in [1.600,1.900,2.020]],
               .018,mat('Rubber'))
        h.box('Handle_'+tag,(sg*.806,.200,.870),(.025,.155,.030),mat('Rubber'))
        h.tube('DoorSeam_'+tag,[(sg*.806,y,z) for y,z in
               [(.360,.922),(.380,.700),(.380,.245),(-.915,.245),(-.940,.870)]],
               .0025,mat('Rubber'))
    h.box('RearBlackPanel',(0,2.115,.719),(.590,.030,.165),mat('Rubber'))
    # A single period mirror on the left, sized within the body width.
    h.box('MirrorStem_L',(.775,-.760,.963),(.040,.050,.090),mat('Chrome'))
    h.box('Mirror_L',(.755,-.770,1.005),(.090,.145,.075),mat('Chrome'))
    save()


def capture(stem,direction,scale=4.9,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)


def report():
    rows = [{'name':o.name,'bounds_m':[round(v,5) for v in cb.world_bbox(o)]}
            for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    print(json.dumps(rows,indent=2))
    print('OBJECT_COUNT',len(rows))
    return rows


def finish():
    """Complete-shell bounds for Stage B; fit trim-inclusive published dimensions."""
    configure()
    cabin = bpy.data.objects.get(P+'_Cabin')
    hull = bpy.data.objects[P+'_Hull']
    if cabin:
        bpy.ops.object.select_all(action='DESELECT')
        hull.select_set(True)
        cabin.select_set(True)
        bpy.context.view_layer.objects.active = hull
        bpy.ops.object.join()
    objects = [o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    maxx = max(abs(v.co.x) for o in objects for v in o.data.vertices)
    ends = {sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            v.co.x *= .805/maxx
            sg = -1 if v.co.y<0 else 1
            a = abs(v.co.y)
            if a>1.750:
                v.co.y = sg*(1.750+(a-1.750)*(.4275)/(ends[sg]-1.750))
    save()


def export():
    configure()
    h.export()
