"""Datsun 100A / Cherry E10 two-door saloon, photograph-derived Stage A.

References: citycars/references/nissan-cherry-e10/*.jpg, inspected 2026-11-17.
1 is a moving oblique flank view, 2 a P-registered front three-quarter,
3 rear three-quarter, 4 a FOUR-door used only for nose details.
Dimensions supplied from English Wikipedia Nissan Cherry E10 infobox.
Oblique coordinates are estimates, not orthographic measurements.
"""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT = os.path.dirname(__file__)
P = 'NissanCherryE10'
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'nissan-cherry-e10.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'nissan-cherry-e10')
BODY = [(-1.78,.665,.805),(-1.70,.708,.850),(-1.48,.737,.875),
        (-1.16,.745,.900),(-.80,.745,.925),(0,.745,.925),
        (.65,.744,.935),(1.18,.735,.925),(1.48,.715,.885),
        (1.72,.680,.825),(1.78,.655,.780)]
ROOF = [(-.82,.925,.685),(-.66,1.120,.648),(-.45,1.325,.605),
        (-.32,1.355,.598),(0,1.355,.596),(.46,1.350,.600),
        (.64,1.318,.608),(.82,1.220,.630),(1.02,1.075,.653),
        (1.25,.940,.680)]
BASE = .902
BASE_W = .695
FA, RA, WR = -1.160, 1.175, .265


def configure():
    h.P, h.MASTER, h.REF, h.BODY, h.ROOF = P, MASTER, REF, BODY, ROOF


def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)


def shell():
    configure()
    if bpy.data.scenes.get(P+'StageA'):
        raise RuntimeError('Existing E10 scene: do not overwrite without review')
    scene = bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene = scene
    vals = [i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system = next(v for v in vals if v == 'METRIC')
    scene.unit_settings.scale_length = 1
    # Neutral inspection paint only: no colourway selection is made here.
    paint = cb.material(P+'Paint',(.55,.55,.55,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.018,.018,.018)),
                     ('Chrome',(.63,.63,.63)),('Hub',(.32,.32,.32)),
                     ('Lamp',(.92,.92,.86)),('Tail',(.62,.012,.012)),
                     ('Amber',(.95,.25,.008)),('Plate',(.85,.85,.80)),
                     ('RearPlate',(.85,.62,.025))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.7)
    ys = sorted(set([r[0] for r in BODY]+[
        cy+.284*math.cos(i*math.pi/24) for cy in (FA,RA) for i in range(25)]))
    verts = []
    for y in ys:
        w,z = h.interp(BODY,y,1),h.interp(BODY,y,2)
        under = .225
        for cy in (FA,RA):
            d = abs(y-cy)
            if d < .284:
                under = max(under,WR+math.sqrt(max(0,.284**2-d*d)))
        verts.extend([(-w*.97,y,under),(-w,y,max(under+.012,.36)),
                      (-w*.998,y,max(under+.025,z-.095)),
                      (-w*.96,y,z-.012),(-w*.55,y,z+.012),
                      (0,y,z+.020),(w*.55,y,z+.012),(w*.96,y,z-.012),
                      (w*.998,y,max(under+.025,z-.095)),
                      (w,y,max(under+.012,.36)),(w*.97,y,under)])
    faces = [tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        faces.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,
                       i*11+(j+1)%11) for j in range(11)])
    hull = h.mesh('Hull',verts,faces,paint)
    verts = []
    for y,z,w in ROOF:
        verts.extend([(-BASE_W,y,BASE),(-w,y,z),(0,y,z+.025),
                      (w,y,z),(BASE_W,y,BASE)])
    faces = [tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        faces.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,
                       i*5+(j+1)%5) for j in range(5)])
    cabin = h.mesh('Cabin',verts,faces,paint)
    # Complete support hull includes both lower body and upper painted shell.
    bpy.ops.object.select_all(action='DESELECT')
    hull.select_set(True)
    cabin.select_set(True)
    bpy.context.view_layer.objects.active = hull
    bpy.ops.object.join()
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in [('F',FA),('R',RA)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.700,cy,WR,WR,.145,
                           [bpy.data.materials[P+'Rubber'],bpy.data.materials[P+'Hub']])
    save()


def side(y,z,sg):
    top,w = h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t = (z-BASE)/(top-BASE)
    return (sg*(BASE_W*(1-t)+w*t),y,z)


def glazing():
    configure()
    glass = bpy.data.materials[P+'Glass']
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith(P+'_') and any(s in ob.name for s in
                ['Windscreen','RearScreen','DoorGlass','QuarterGlass']):
            bpy.data.objects.remove(ob,do_unlink=True)
    for name,y0,y1,normal in [('Windscreen',-.785,-.470,(0,-.76,.65)),
                              ('RearScreen',.705,1.185,(0,.60,.80))]:
        rows = [y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n = Vector(normal).normalized()
        verts = []
        for y in rows:
            z,w = h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.040,0,w-.040]:
                verts.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k = len(verts)
        verts += [tuple(Vector(p)-n*.030) for p in verts]
        faces = []
        for i in range(len(rows)-1):
            for j in range(2):
                q = (i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                faces += [q,tuple(a+k for a in reversed(q))]
        rim = [0,1,2]+[i*3+2 for i in range(1,len(rows))]+[
            (len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        faces.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,verts,faces,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('DoorGlass',[(-.745,.955),(-.605,1.110),(-.423,1.288),
                          (-.305,1.317),(.155,1.317),(.175,.950)]),
            ('QuarterGlass',[(.240,.950),(.220,1.317),(.445,1.313),
                             (.605,1.283),(.700,1.230),(.740,1.165),
                             (.740,1.065),(.710,1.010),(.660,.975),
                             (.565,.955),(.430,.950)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.21))
    save()


def disc(name,x,y,z,r,mat):
    pts = [(x+r*math.cos(i*math.tau/20),y,z+r*math.sin(i*math.tau/20))
           for i in range(20)]
    return h.panel(name,pts,mat,(0,-1,0),.015,.040)


def details():
    configure()
    paint,dark,chrome,lamp,red,amber,white,yellow = [
        bpy.data.materials[P+n] for n in
        ['Paint','Rubber','Chrome','Lamp','Tail','Amber','Plate','RearPlate']]
    # Flat black grille and two round headlamps; inset round amber indicators.
    h.box('Grille',(0,-1.780,.683),(1.255,.050,.223),dark)
    h.tube('GrilleSurround',[(-.653,-1.810,.565),(-.675,-1.810,.725),
           (-.620,-1.810,.807),(-.440,-1.810,.785),(0,-1.810,.770),
           (.440,-1.810,.785),(.620,-1.810,.807),(.675,-1.810,.725),
           (.653,-1.810,.565),(-.653,-1.810,.565)],.010,chrome)
    h.box('Badge',(0,-1.825,.685),(.100,.025,.070),chrome)
    for tag,sg in [('L',1),('R',-1)]:
        disc('HeadlampRim_'+tag,sg*.526,-1.795,.687,.117,chrome)
        disc('Headlamp_'+tag,sg*.526,-1.815,.687,.100,lamp)
        disc('FrontIndicator_'+tag,sg*.345,-1.815,.680,.049,amber)
        h.box('SideIndicator_'+tag,(sg*.743,-1.390,.771),(.020,.116,.034),amber)
        # Tall, outboard, slightly rounded lamp assemblies in the rear photograph.
        h.box('TaillampFrame_'+tag,(sg*.526,1.778,.657),(.198,.045,.236),dark)
        h.box('Taillamp_'+tag,(sg*.526,1.803,.685),(.163,.022,.145),red)
        h.box('ReverseLamp_'+tag,(sg*.526,1.810,.586),(.143,.018,.045),lamp)
        # One opening door per side, followed by the large curved fixed quarter.
        h.box('Handle_'+tag,(sg*.746,.120,.851),(.025,.119,.032),chrome)
        h.tube('DoorSeam_'+tag,[(sg*.718,.205,.915),(sg*.746,.205,.750),
               (sg*.746,.200,.420),(sg*.724,.155,.245)],.0025,dark)
        h.tube('SillTrim_'+tag,[(sg*.724,-.840,.247),(sg*.725,.855,.247)],.011,chrome)
        # Circular C-pillar vent visible in the early two-door photographs.
        cy,cz = 1.035,1.005
        pts = [side(cy+.045*math.cos(i*math.tau/16),
                    cz+.035*math.sin(i*math.tau/16),sg) for i in range(16)]
        h.panel('PillarVent_'+tag,pts,dark,(sg,0,.2),.015,.030)
        # Small wing-mounted mirror, mounted directly on the bonnet shoulder.
        h.tube('MirrorStem_'+tag,[(sg*.655,-.905,.925),(sg*.690,-.920,1.008)],.014,chrome)
        h.box('Mirror_'+tag,(sg*.689,-.935,1.015),(.095,.080,.045),chrome)
    for end,sg in [('F',-1),('R',1)]:
        h.tube('Bumper_'+end,[(-.700,sg*1.635,.485),(-.699,sg*1.735,.485),
               (-.630,sg*1.790,.485),(.630,sg*1.790,.485),
               (.699,sg*1.735,.485),(.700,sg*1.635,.485)],.035,chrome)
        h.box('Plate_'+end,(0,sg*1.816,.468 if sg<0 else .660),
              (.320,.028,.090 if sg<0 else .150),white if sg<0 else yellow)
    boot_handle()
    # Preserve axles; fit only bumper/plate ends to the overall 3.660 m.
    objects = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    ends = {sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg = -1 if v.co.y<0 else 1
            a = abs(v.co.y)
            if a>1.60:
                v.co.y = sg*(1.60+(a-1.60)*(.230)/(ends[sg]-1.60))
    save()


def boot_handle():
    """Seat the small chrome handle into the actual tail-panel top."""
    configure()
    old = bpy.data.objects.get(P+'_BootHandle')
    if old:
        bpy.data.objects.remove(old,do_unlink=True)
    h.tube('BootHandle',[(-.140,1.778,.780),(0,1.785,.784),
                        (.140,1.778,.780)],.010,bpy.data.materials[P+'Chrome'])


def export():
    configure()
    h.export()


def capture(stem,direction,scale=4.4,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)


def bounds(path):
    configure()
    h.bounds(path)
